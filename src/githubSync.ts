import { z } from 'zod';
import { parsePersonal, canonical, type PersonalData } from './personalData';

export const syncConfigSchema=z.object({
 owner:z.string().trim().regex(/^[a-zA-Z0-9][a-zA-Z0-9-]*$/,'请填写 GitHub 用户或组织名'),
 repo:z.string().trim().regex(/^[a-zA-Z0-9_.-]+$/,'请填写数据仓库名称'),
 branch:z.string().trim().min(1,'请填写已存在的分支'),
 path:z.string().trim().min(1).refine(p=>!p.startsWith('/')&&p.endsWith('.json')&&p.split('/').every(s=>s!==''&&s!=='.'&&s!=='..')&&![...p].some(c=>c==='\\'||c.charCodeAt(0)<32),'文件路径须为仓库内的相对 JSON 路径'),
});
export type SyncConfig=z.infer<typeof syncConfigSchema>;
export type RemoteFile={data:PersonalData|null;sha?:string};
export class SyncError extends Error {
 constructor(message:string,public retryable=false,public conflict=false,public retryAfterMs=0){super(message);}
}
const LIMIT=30*1024*1024;
export function encodeUtf8(value:string){
 const bytes=new TextEncoder().encode(value);if(bytes.length>LIMIT)throw new SyncError('学习记录超过 30MB，请拆分归档后重试');
 let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
 return btoa(binary);
}
export function decodeUtf8(value:string){
 try{
  if(value.length>LIMIT*1.5)throw Error();
  const binary=atob(value.replace(/\s/g,''));
  return new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(binary,c=>c.charCodeAt(0)));
 }catch{throw new SyncError('远端文件不是有效的 UTF-8 / Base64；本地数据已保留');}
}
export interface SyncTransport {
 inspect(signal:AbortSignal):Promise<{private:boolean}>;
 read(signal:AbortSignal):Promise<RemoteFile>;
 write(data:PersonalData,sha:string|undefined,signal:AbortSignal):Promise<void>;
}
export class GitHubTransport implements SyncTransport {
 private readonly root:string;
 private readonly file:string;
 // Native browser fetch requires its global receiver; calling an unbound copy as this.send throws.
 constructor(private readonly config:SyncConfig,private readonly token:string,private readonly send:typeof fetch=globalThis.fetch.bind(globalThis)){
  this.root=`https://api.github.com/repos/${encodeURIComponent(config.owner)}/${encodeURIComponent(config.repo)}`;
  this.file=`${this.root}/contents/${config.path.split('/').map(encodeURIComponent).join('/')}`;
 }
 private async request(url:string,signal:AbortSignal,init:RequestInit={}){
  const controller=new AbortController(),abort=()=>controller.abort();
  signal.addEventListener('abort',abort,{once:true});if(signal.aborted)controller.abort();
  const timer=setTimeout(abort,20000);
  try{
   const response=await this.send(url,{...init,signal:controller.signal,redirect:'error',cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',headers:{Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',Authorization:`Bearer ${this.token}`,...(init.body?{'Content-Type':'application/json'}:{})}});
   if(response.ok||response.status===404)return response;
   if(response.status===409||response.status===422)throw new SyncError(`GitHub 文件发生并发变更或写入校验失败（${response.status}）`,true,true);
   if(response.status===401)throw new SyncError('GitHub 令牌无效或已过期，请重新输入并连接（401）');
   const reset=Number(response.headers.get('x-ratelimit-reset'))*1000-Date.now();
   const retry=Number(response.headers.get('retry-after'))*1000;
   if(response.status===429||(response.status===403&&(response.headers.get('x-ratelimit-remaining')==='0'||retry>0)))throw new SyncError('GitHub 请求限流，稍后自动重试',true,false,Math.max(retry,reset,60000));
   if(response.status===403)throw new SyncError('GitHub 拒绝访问：检查数据仓库的 Contents 读写权限、组织审批及分支保护（403）');
   throw new SyncError(`GitHub 请求失败（${response.status}）`,response.status>=500);
  }catch(error){
   if(error instanceof SyncError)throw error;
   // Never expose arbitrary fetch messages, request objects or response bodies (may contain credentials).
   throw new SyncError('网络不可用、请求超时或被浏览器阻止；本地数据已保留',true);
  }finally{clearTimeout(timer);signal.removeEventListener('abort',abort);}
 }
 async inspect(signal:AbortSignal){
  const repo=await this.request(this.root,signal);
  if(repo.status===404)throw new SyncError('数据仓库不存在或令牌无权访问（404）；请检查仓库名和授权范围');
  const info=await repo.json() as {private?:boolean};
  return {private:info.private===true};
 }
 async read(signal:AbortSignal):Promise<RemoteFile>{
  const response=await this.request(`${this.file}?ref=${encodeURIComponent(this.config.branch)}`,signal);
  if(response.status===404){
   // A hidden repository or nonexistent branch must never be mistaken for an empty sync file.
   const branch=await this.request(`${this.root}/branches/${encodeURIComponent(this.config.branch)}`,signal);
   if(branch.status===404)throw new SyncError('数据仓库或分支不存在，或令牌无权访问（404）；请先创建分支并授权');
   return {data:null};
  }
  try{
   const file=await response.json() as {type?:string;sha?:string;content?:string;encoding?:string;size?:number};
   if(file.type!=='file'||!file.sha||Number(file.size)>LIMIT)throw Error();
   let content=file.content;
   if(file.encoding==='none'){
    // Blob SHA pins this second read to the exact revision, even if the branch changes meanwhile.
    const blob=await this.request(`${this.root}/git/blobs/${encodeURIComponent(file.sha)}`,signal);
    if(!blob.ok)throw Error();
    const body=await blob.json() as {content?:string;encoding?:string};
    if(body.encoding!=='base64')throw Error();content=body.content;
   }else if(file.encoding!=='base64')throw Error();
   if(typeof content!=='string')throw Error();
   return {data:parsePersonal(JSON.parse(decodeUtf8(content))),sha:file.sha};
  }catch(error){
   if(error instanceof SyncError)throw error;
   throw new SyncError('远端学习文件格式错误、版本不支持或超过 30MB；未覆盖远端，本地数据已保留');
  }
 }
 async write(data:PersonalData,sha:string|undefined,signal:AbortSignal){
  const response=await this.request(this.file,signal,{method:'PUT',body:JSON.stringify({message:'Sync personal learning records',content:encodeUtf8(canonical(data)),branch:this.config.branch,...(sha?{sha}:{})})});
  if(response.status===404)throw new SyncError('写入失败：检查数据仓库、分支与 Contents 读写权限（404）');
 }
}
