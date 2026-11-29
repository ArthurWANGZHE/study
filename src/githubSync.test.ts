import { afterEach, expect, it, vi } from 'vitest';
import { GitHubTransport, encodeUtf8, decodeUtf8, syncConfigSchema } from './githubSync';
import { emptyPersonal, canonical } from './personalData';
import { loadSyncConfig, saveSyncConfig } from './syncManager';

const config={owner:'a-user',repo:'private-data',branch:'sync/records',path:'学习/个人 records.json'};
const signal=()=>new AbortController().signal;
const json=(value:unknown,status=200,headers:Record<string,string>={})=>new Response(JSON.stringify(value),{status,headers});
const content=(value:unknown,sha='sha-1')=>json({type:'file',sha,encoding:'base64',content:encodeUtf8(JSON.stringify(value))});
afterEach(()=>{vi.unstubAllEnvs();vi.unstubAllGlobals();vi.useRealTimers();});

it('calls the default browser fetch with its global receiver',async()=>{
 // Browser fetch rejects an unrelated receiver; Node fetch and injected arrows do not.
 const browserFetch=vi.fn(function(this:unknown){
  if(this!==globalThis)throw new TypeError('Illegal invocation');
  return Promise.resolve(json({private:true}));
 });
 vi.stubGlobal('fetch',browserFetch);
 const client=new GitHubTransport(config,'fixture-secret');
 await expect(client.inspect(signal())).resolves.toEqual({private:true});
 expect(browserFetch).toHaveBeenCalledTimes(1);
});

it('roundtrips UTF-8 Chinese, emoji, multiline notes and large content without stack overflow',()=>{
 const text='中文🚘\n笔记'.repeat(100000);expect(decodeUtf8(encodeUtf8(text))).toBe(text);
 expect(()=>decodeUtf8('not base64!')).toThrow('UTF-8');expect(()=>decodeUtf8('/w==')).toThrow('UTF-8');
});
it('uses the absolute GitHub API independent of Pages base, encodes paths and sends SHA on updates',async()=>{
 vi.stubEnv('BASE_URL','/renamed-pages-repository/');
 const send=vi.fn().mockResolvedValueOnce(content(emptyPersonal())).mockResolvedValueOnce(json({content:{sha:'sha-2'}}));
 const client=new GitHubTransport(config,'fixture-secret',send);const remote=await client.read(signal());await client.write(emptyPersonal(),remote.sha,signal());
 const [url,init]=send.mock.calls[0];
 expect(url).toBe('https://api.github.com/repos/a-user/private-data/contents/%E5%AD%A6%E4%B9%A0/%E4%B8%AA%E4%BA%BA%20records.json?ref=sync%2Frecords');
 expect(url).not.toContain('renamed-pages');expect(url).not.toContain('fixture-secret');
 expect(init).toMatchObject({credentials:'omit',redirect:'error',cache:'no-store',headers:{Authorization:'Bearer fixture-secret'}});
 const body=JSON.parse(send.mock.calls[1][1].body);expect(body).toMatchObject({sha:'sha-1',branch:config.branch});expect(decodeUtf8(body.content)).toBe(canonical(emptyPersonal()));
});
it('creates a missing JSON only after proving the repository branch is accessible',async()=>{
 const send=vi.fn().mockResolvedValueOnce(json({},404)).mockResolvedValueOnce(json({name:config.branch})).mockResolvedValueOnce(json({},201));
 const client=new GitHubTransport(config,'fixture-secret',send);expect(await client.read(signal())).toEqual({data:null});await client.write(emptyPersonal(),undefined,signal());
 expect(send.mock.calls[1][0]).toContain('/branches/sync%2Frecords');expect(JSON.parse(send.mock.calls[2][1].body)).not.toHaveProperty('sha');
});
it('reports inaccessible repositories and branches rather than overwriting a supposedly missing file',async()=>{
 const send=vi.fn().mockResolvedValue(json({},404)),client=new GitHubTransport(config,'fixture-secret',send);
 await expect(client.inspect(signal())).rejects.toThrow('授权范围');await expect(client.read(signal())).rejects.toThrow('先创建分支');
 expect(send.mock.calls.every(([,init])=>init.method!=='PUT')).toBe(true);
});
it('loads files over the Contents inline limit from the pinned blob SHA',async()=>{
 const send=vi.fn().mockResolvedValueOnce(json({type:'file',sha:'blob-sha',encoding:'none',size:1100000})).mockResolvedValueOnce(json({encoding:'base64',content:encodeUtf8(JSON.stringify(emptyPersonal()))}));
 expect((await new GitHubTransport(config,'fixture-secret',send).read(signal())).sha).toBe('blob-sha');expect(send.mock.calls[1][0]).toContain('/git/blobs/blob-sha');
});
it('rejects bad schema/base64, directories and unsupported versions without writing',async()=>{
 for(const response of [content({...emptyPersonal(),version:99}),content({token:'fixture-secret'}),json({type:'dir',sha:'x'}),json({type:'file',sha:'x',encoding:'base64',content:'%%%bad'})]){
  const send=vi.fn().mockResolvedValue(response);await expect(new GitHubTransport(config,'fixture-secret',send).read(signal())).rejects.toThrow();expect(send).toHaveBeenCalledTimes(1);
 }
});
it('classifies auth/permission failures, conflicts and rate limits with safe messages',async()=>{
 for(const [status,headers,expected] of [[401,{}, {retryable:false}],[403,{}, {retryable:false}],[409,{}, {retryable:true,conflict:true}],[422,{}, {retryable:true,conflict:true}],[503,{}, {retryable:true}],[429,{'retry-after':'120'},{retryable:true,retryAfterMs:120000}]] as const){
  const send=vi.fn().mockResolvedValue(json({message:'fixture-secret'},status,headers));
  const error=await new GitHubTransport(config,'fixture-secret',send).write(emptyPersonal(),'sha',signal()).catch(e=>e);
  expect(error).toMatchObject(expected);expect(error.message).not.toContain('fixture-secret');
 }
 const send=vi.fn().mockRejectedValue(Error('fixture-secret leaked by a proxy'));
 await expect(new GitHubTransport(config,'fixture-secret',send).read(signal())).rejects.toThrow('网络不可用');
});
it('times out hanging requests and supports disconnect cancellation',async()=>{
 vi.useFakeTimers();
 const send=vi.fn((_url:unknown,init?:RequestInit)=>new Promise<Response>((_resolve,reject)=>init?.signal?.addEventListener('abort',()=>reject(Error('aborted')))));
 const client=new GitHubTransport(config,'fixture-secret',send),controller=new AbortController();
 const read=client.read(controller.signal).catch(e=>e);await vi.advanceTimersByTimeAsync(20001);expect((await read).retryable).toBe(true);
 const cancelled=client.read(controller.signal).catch(e=>e);controller.abort();expect((await cancelled).retryable).toBe(true);
});
it('persists only allowlisted nonsecret config scoped to the Pages base path',()=>{
 const values=new Map<string,string>(),storage={getItem:(k:string)=>values.get(k)??null,setItem:(k:string,v:string)=>{values.set(k,v);}};
 saveSyncConfig(storage,'/first/',{...config,token:'fixture-secret'} as typeof config);
 expect([...values.values()].join()).not.toContain('fixture-secret');expect(loadSyncConfig(storage,'/first/')).toEqual(config);expect(loadSyncConfig(storage,'/other/')).toBeUndefined();
 for(const path of ['/records.json','../records.json','a//records.json','a\\records.json'])expect(syncConfigSchema.safeParse({...config,path}).success).toBe(false);
});
