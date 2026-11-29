import { useEffect, useRef, useState, useSyncExternalStore, type FormEvent } from 'react';
import { syncManager, loadSyncConfig, saveSyncConfig } from './syncManager';
import { syncConfigSchema, type SyncConfig } from './githubSync';

export function useSyncState(){return useSyncExternalStore(syncManager.subscribe,syncManager.getSnapshot,syncManager.getSnapshot);}
export function syncLabel(state:ReturnType<typeof useSyncState>){
 if(!state.connected)return '同步未连接';
 if(!state.enabled)return '同步已暂停';
 if(state.running)return '正在同步';
 if(state.error)return '同步失败 · 待重试';
 return state.pending?'有待同步记录':'学习记录已同步';
}
/** A remote refresh must not turn an untouched, stale textarea into a new local edit on blur. */
export function NoteEditor({value,onSave}:{value:string;onSave:(text:string)=>void}){
 const [draft,setDraft]=useState(value),dirty=useRef(false);
 useEffect(()=>{if(!dirty.current)setDraft(value);},[value]);
 return <textarea value={draft} placeholder="记录理解、证据、与项目的差异…" onChange={event=>{dirty.current=true;setDraft(event.target.value);}} onBlur={()=>{if(dirty.current){dirty.current=false;onSave(draft);}}}/>;
}
export default function SyncSettings(){
 const state=useSyncState();
 const [config,setConfig]=useState<SyncConfig>(()=>{
  if(typeof localStorage!=='undefined'){const stored=loadSyncConfig(localStorage,import.meta.env.BASE_URL);if(stored)return stored;}
  return {owner:'',repo:'',branch:'main',path:'learning/records.json'};
 });
 const [token,setToken]=useState(''),[error,setError]=useState('');
 async function connect(event:FormEvent){
  event.preventDefault();setError('');
  const parsed=syncConfigSchema.safeParse(config);
  if(!parsed.success){setError(parsed.error.issues.map(i=>i.message).join('；'));return;}
  if(!token.trim()){setError('请在网页中输入令牌');return;}
  // Persist an explicit allowlist before connecting. Never persist the form or the token.
  try{saveSyncConfig(localStorage,import.meta.env.BASE_URL,parsed.data);}catch{setError('浏览器不允许保存配置；本次连接仍可使用，刷新后需重新填写。');}
  const secret=token;setToken('');
  await syncManager.connect(parsed.data,secret);
 }
 return <section className="panel sync-settings"><div className="section-head"><h3>GitHub 个人学习同步</h3><span role="status">{syncLabel(state)}</span></div>
  <p>每台设备连接同一私有数据仓库后，自动合并学习记录。题库和教材仍由网站仓库维护。建议使用独立的私有仓库，避免公开记录或触发网站部署。</p>
  <form onSubmit={event=>void connect(event)}>
   <div className="sync-fields">{([['owner','用户或组织'],['repo','数据仓库名'],['branch','分支'],['path','JSON 文件路径']] as const).map(([key,label])=><label className="field" key={key}>{label}<input required aria-label={label} value={config[key]} disabled={state.connected} onChange={event=>setConfig({...config,[key]:event.target.value})} autoCapitalize="none" autoCorrect="off" spellCheck={false}/></label>)}</div>
   {!state.connected&&<><label className="field">Fine-grained Token（仅内存，刷新后重新输入）<input type="password" aria-label="GitHub 令牌" value={token} onChange={event=>setToken(event.target.value)} autoComplete="off" autoCapitalize="none" spellCheck={false} required/></label><button className="primary" type="submit">连接并合并同步</button></>}
  </form>
  {state.connected&&<div className="row wrap"><label className="row"><input type="checkbox" checked={state.enabled} onChange={event=>syncManager.setEnabled(event.target.checked)}/>启用同步</label><button className="primary" disabled={!state.enabled||state.running} onClick={()=>void syncManager.retry()}>立即同步</button><button onClick={()=>{syncManager.disconnect();setToken('');}}>断开并清除内存令牌</button></div>}
  <p className="caption" aria-live="polite">最后成功：{state.lastSuccess?new Date(state.lastSuccess).toLocaleString():'尚未同步'} · {state.pending?'有待同步数据':'暂无待同步数据'}</p>
  {(error||state.error)&&<p role="alert" className="error-box">{error||state.error}</p>}
  {state.warning&&<p role="alert" className="notice">{state.warning}</p>}
  <p className="caption muted">GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens：仅选择数据仓库，Repository permissions 中将 Contents 设为 Read and write。先用 README 初始化仓库及目标分支，数据文件无需手工创建。令牌不会写入浏览器持久存储、学习备份或网站构建；不要发到聊天中。</p>
  <p className="caption muted">首次连接先读取并合并，再上传本机已有记录。学习变更后约 1.5 秒上传；在线时每分钟、回到页面和恢复网络时检查更新。离线可继续学习。笔记按字段的修改时间合并，同一字段同时编辑时较新的版本生效；同步前后建议保留 JSON 备份。</p>
 </section>;
}
