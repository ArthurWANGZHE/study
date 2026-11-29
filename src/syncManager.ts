import { liveQuery, type Subscription } from 'dexie';
import { db, readPersonal, mergeIntoLocal, type LearningDB } from './db';
import { canonical, type PersonalData } from './personalData';
import { GitHubTransport, SyncError, syncConfigSchema, type SyncConfig, type SyncTransport } from './githubSync';

export type SyncState={connected:boolean;enabled:boolean;pending:boolean;running:boolean;lastSuccess?:number;error:string;warning:string};
type Environment={online:()=>boolean;now:()=>number;debounceMs:number;pollMs:number;retryMs:number};
const defaults:Environment={online:()=>typeof navigator==='undefined'||navigator.onLine,now:()=>Date.now(),debounceMs:1500,pollMs:60000,retryMs:5000};
/** One serialized sync loop per tab. GitHub SHA provides concurrency control between tabs/devices. */
export class SyncManager {
 private state:SyncState={connected:false,enabled:true,pending:false,running:false,error:'',warning:''};
 private listeners=new Set<()=>void>();
 private transport?:SyncTransport;
 private controller?:AbortController;
 private subscription?:Subscription;
 private timer?:ReturnType<typeof setTimeout>;
 private poll?:ReturnType<typeof setInterval>;
 private active?:Promise<void>;
 private observed?:string;
 private retryMs=5000;
 private stopped=false;
 private authBlocked=false;
 private retryNotBefore=0;
 private needsInspect=true;
 constructor(private readonly database:LearningDB=db,private readonly env:Environment=defaults){}
 getSnapshot=()=>this.state;
 subscribe=(listener:()=>void)=>{this.listeners.add(listener);return()=>{this.listeners.delete(listener);};};
 private update(patch:Partial<SyncState>){this.state={...this.state,...patch};for(const listener of this.listeners)listener();}
 start(){
  if(this.subscription)return;
  this.stopped=false;
  this.subscription=liveQuery(()=>readPersonal(this.database)).subscribe({next:data=>{
   const value=canonical(data);
   if(value!==this.observed){this.observed=value;this.update({pending:true});this.schedule(this.env.debounceMs);}
  },error:()=>this.update({pending:true,error:'无法读取本地学习记录，请检查浏览器存储权限'})});
  if(typeof window!=='undefined'){window.addEventListener('online',this.wake);window.addEventListener('offline',this.offline);window.addEventListener('focus',this.wake);}
  if(typeof document!=='undefined')document.addEventListener('visibilitychange',this.visible);
  this.poll=setInterval(()=>{if(typeof document==='undefined'||document.visibilityState==='visible')this.wake();},this.env.pollMs);
 }
 stop(){this.disconnect();this.stopped=true;this.subscription?.unsubscribe();this.subscription=undefined;if(this.poll)clearInterval(this.poll);if(typeof window!=='undefined'){window.removeEventListener('online',this.wake);window.removeEventListener('offline',this.offline);window.removeEventListener('focus',this.wake);}if(typeof document!=='undefined')document.removeEventListener('visibilitychange',this.visible);}
 private visible=()=>{if(document.visibilityState==='visible')this.wake();};
 private offline=()=>{if(this.state.connected)this.update({pending:true,error:'当前离线，继续本地学习；恢复网络后自动重试'});};
 wake=()=>{if(this.state.connected&&this.state.enabled&&!this.authBlocked)void this.syncNow();};
 setEnabled(enabled:boolean){
  if(this.timer)clearTimeout(this.timer);
  if(!enabled){this.controller?.abort();this.controller=undefined;this.active=undefined;}
  this.update({enabled,...(!enabled?{running:false}:{})});if(enabled)this.wake();
 }
 async connect(config:SyncConfig,token:string,transport?:SyncTransport){
  const validated=syncConfigSchema.parse(config);
  if(!token.trim())throw new SyncError('请在网页中输入 GitHub 令牌');
  this.disconnect();this.stopped=false;this.authBlocked=false;this.retryMs=this.env.retryMs;this.retryNotBefore=0;this.needsInspect=true;
  this.transport=transport??new GitHubTransport(validated,token.trim());
  this.update({connected:true,enabled:true,pending:true,lastSuccess:undefined,error:'',warning:''});
  await this.syncNow(true);
 }
 disconnect(){
  this.controller?.abort();this.controller=undefined;this.transport=undefined;this.active=undefined;
  if(this.timer)clearTimeout(this.timer);this.timer=undefined;
  this.update({connected:false,running:false,error:'',warning:''});
 }
 private schedule(ms:number){
  if(this.timer)clearTimeout(this.timer);
  if(!this.transport||!this.state.enabled||this.stopped||this.authBlocked)return;
  this.timer=setTimeout(()=>{this.timer=undefined;void this.syncNow();},Math.max(ms,this.retryNotBefore-this.env.now()));
 }
 syncNow(inspect=false):Promise<void>{
  if(!this.transport||!this.state.enabled||this.stopped||this.authBlocked)return Promise.resolve();
  if(this.active)return this.active;
  if(this.retryNotBefore>this.env.now()){this.schedule(this.retryNotBefore-this.env.now());return Promise.resolve();}
  if(this.timer)clearTimeout(this.timer);this.timer=undefined;
  if(!this.env.online()){this.offline();return Promise.resolve();}
  const transport=this.transport,controller=new AbortController();this.controller=controller;
  const current=()=>!controller.signal.aborted&&this.transport===transport&&this.state.enabled;
  this.update({running:true,error:''});
  const run=async()=>{
   try{
    if(inspect||this.needsInspect){const info=await transport.inspect(controller.signal);if(!current())return;this.needsInspect=false;this.update({warning:info.private?'':'当前数据仓库是公开仓库，学习记录会公开。建议断开并改用独立私有仓库。'});}
    let uploaded:PersonalData|undefined;
    for(let attempt=0;attempt<3;attempt++){
     const remote=await transport.read(controller.signal);if(!current())return;
     const merged=await mergeIntoLocal(remote.data??{format:'autolab-personal',version:1,attempts:[],reviews:[],notes:[],exams:[],study:[]},this.database);if(!current())return;
     try{
      if(!remote.data||canonical(merged)!==canonical(remote.data))await transport.write(merged,remote.sha,controller.signal);
      uploaded=merged;break;
     }catch(error){
      if(!(error instanceof SyncError)||!error.conflict)throw error;
      if(attempt===2)throw new SyncError('连续 3 次遇到并发冲突或写入校验失败；本地记录已保留，请稍后点击立即同步');
     }
    }
    if(!current()||!uploaded)return;
    const latest=await readPersonal(this.database);if(!current())return;
    const pending=canonical(latest)!==canonical(uploaded);this.observed=canonical(latest);this.retryMs=this.env.retryMs;this.retryNotBefore=0;
    this.update({pending,lastSuccess:this.env.now(),error:''});if(pending)this.schedule(this.env.debounceMs);
   }catch(error){
    if(!current())return;
    const failure=error instanceof SyncError?error:new SyncError('同步失败，本地学习记录已保留；请检查存储权限与网络');
    this.authBlocked=!failure.retryable;
    this.update({pending:true,error:failure.message});
    if(failure.retryable){const delay=Math.max(this.retryMs,failure.retryAfterMs);this.retryNotBefore=this.env.now()+delay;this.schedule(delay);this.retryMs=Math.min(this.retryMs*2,60000);}
   }finally{if(this.controller===controller){this.controller=undefined;this.update({running:false});}}
  };
  // Disconnect/reconnect can occur while an old request settles: do not let its promise block a new connection.
  const promise=run();this.active=promise;
  void promise.finally(()=>{if(this.active===promise)this.active=undefined;});
  return promise;
 }
 retry(){this.authBlocked=false;return this.syncNow();}
}

export const syncManager=new SyncManager();
// Only nonsecret configuration is persisted; scope it to this Pages application path.
export const configKey=(base:string)=>`autolab-github-sync:${base}`;
export function loadSyncConfig(storage:Pick<Storage,'getItem'>,base:string):SyncConfig|undefined {
 try{return syncConfigSchema.parse(JSON.parse(storage.getItem(configKey(base))??'null'));}catch{return undefined;}
}
export function saveSyncConfig(storage:Pick<Storage,'setItem'>,base:string,config:SyncConfig){storage.setItem(configKey(base),JSON.stringify(syncConfigSchema.parse(config)));}
