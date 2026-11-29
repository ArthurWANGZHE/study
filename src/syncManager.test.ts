import 'fake-indexeddb/auto';
import { afterEach, expect, it, vi } from 'vitest';
import { LearningDB, recordAttempt, patchNote, readPersonal, backup } from './db';
import { SyncManager } from './syncManager';
import { SyncError, type SyncTransport } from './githubSync';
import { emptyPersonal, mergePersonal, type PersonalData } from './personalData';
import type { Attempt } from './models';
const config={owner:'user',repo:'data',branch:'main',path:'records.json'};
const attempt=(id:string,at=1):Attempt=>({id,questionId:'q',at,correct:false,answers:[],seconds:3,mode:'practice',reason:''});
const databases:LearningDB[]=[],managers:SyncManager[]=[];
const create=(online=()=>true)=>{
 const db=new LearningDB('manager-'+crypto.randomUUID());databases.push(db);
 const manager=new SyncManager(db,{online,now:()=>Date.now(),debounceMs:30,pollMs:60000,retryMs:40});managers.push(manager);
 return {db,manager};
};
class Remote implements SyncTransport {
 data:PersonalData|null=null;revision=0;
 inspect=vi.fn(async()=>({private:true}));
 read=vi.fn(async()=>({data:structuredClone(this.data),sha:this.data?'sha'+this.revision:undefined}));
 write=vi.fn(async(data:PersonalData,sha:string|undefined)=>{
  if(sha!==(this.data?'sha'+this.revision:undefined))throw new SyncError('conflict',true,true);
  this.data=structuredClone(data);this.revision++;
 });
 add(id:string){this.data=mergePersonal(this.data??emptyPersonal(),{...emptyPersonal(),attempts:[attempt(id)]});this.revision++;}
}
const deferred=()=>{let resolve!:()=>void;const promise=new Promise<void>(r=>{resolve=r;});return {promise,resolve};};
afterEach(async()=>{for(const m of managers.splice(0))m.stop();for(const db of databases.splice(0))await db.delete();vi.unstubAllGlobals();});

it('automatically pulls and merges on first connection, then performs repeat sync without extra commits',async()=>{
 const {db,manager}=create(),remote=new Remote();remote.add('other');await recordAttempt(attempt('local'),db);
 await manager.connect(config,'fixture-secret',remote);
 expect((await db.attempts.toArray()).map(a=>a.id)).toEqual(['local','other']);expect(remote.data?.attempts).toHaveLength(2);
 expect(manager.getSnapshot()).toMatchObject({pending:false,running:false,error:''});expect(manager.getSnapshot().lastSuccess).toBeGreaterThan(0);
 const writes=remote.write.mock.calls.length;await manager.syncNow();await manager.syncNow();expect(remote.write).toHaveBeenCalledTimes(writes);
});
it('concurrent devices recover from a real SHA conflict and eventually converge',async()=>{
 const a=create(),b=create(),remote=new Remote();await recordAttempt(attempt('a'),a.db);await recordAttempt(attempt('b'),b.db);
 await Promise.all([a.manager.connect(config,'fixture-secret',remote),b.manager.connect(config,'fixture-secret',remote)]);
 expect(remote.data?.attempts.map(a=>a.id)).toEqual(['a','b']);expect(remote.write.mock.calls.length).toBeGreaterThanOrEqual(3);
 await a.manager.syncNow();await b.manager.syncNow();expect(await readPersonal(a.db)).toEqual(await readPersonal(b.db));
});
it('reads the latest SHA and merges again after each conflict',async()=>{
 const {db,manager}=create(),remote=new Remote();await recordAttempt(attempt('local'),db);remote.add('base');
 const write=remote.write.getMockImplementation()!;
 remote.write.mockImplementationOnce(async()=>{remote.add('race1');throw new SyncError('409',true,true);}).mockImplementationOnce(async()=>{remote.add('race2');throw new SyncError('409',true,true);}).mockImplementation(write);
 await manager.connect(config,'fixture-secret',remote);
 expect(remote.data?.attempts).toHaveLength(4);expect(remote.read).toHaveBeenCalledTimes(3);
 expect(remote.write.mock.calls.map(([,sha])=>sha)).toEqual(['sha1','sha2','sha3']);expect(await db.attempts.count()).toBe(4);
});
it('bounds consecutive conflicts at three attempts and retains pending local records',async()=>{
 const {db,manager}=create(),remote=new Remote();await recordAttempt(attempt('kept'),db);
 remote.write.mockRejectedValue(new SyncError('409',true,true));await manager.connect(config,'fixture-secret',remote);
 expect(remote.write).toHaveBeenCalledTimes(3);expect(manager.getSnapshot()).toMatchObject({pending:true,running:false});expect(manager.getSnapshot().error).toContain('3 次');expect(await db.attempts.count()).toBe(1);
 manager.wake();await new Promise(r=>setTimeout(r,70));expect(remote.write).toHaveBeenCalledTimes(3);
});
it('debounces learning changes, including non-text edits, without an upload loop',async()=>{
 const {db,manager}=create(),remote=new Remote();manager.start();await manager.connect(config,'fixture-secret',remote);remote.write.mockClear();
 await Promise.all([patchNote('q',{text:'笔记'},db),patchNote('q',{favorite:true},db),db.study.add({id:'s',at:1,seconds:15,chapterId:'ch01'})]);
 await vi.waitFor(()=>expect(remote.data?.notes[0]).toMatchObject({text:'笔记',favorite:true}));expect(remote.data?.study).toHaveLength(1);
 await new Promise(r=>setTimeout(r,100));expect(remote.write).toHaveBeenCalledTimes(1);expect(manager.getSnapshot().pending).toBe(false);
});
it('keeps changes made while a PUT is in flight and follows up with another upload',async()=>{
 const {db,manager}=create(),remote=new Remote(),entered=deferred(),release=deferred();manager.start();await recordAttempt(attempt('before'),db);
 const write=remote.write.getMockImplementation()!;remote.write.mockImplementationOnce(async(data,sha)=>{entered.resolve();await release.promise;await write(data,sha);});
 const connecting=manager.connect(config,'fixture-secret',remote);await entered.promise;await recordAttempt(attempt('during',2),db);release.resolve();await connecting;
 await vi.waitFor(()=>expect(remote.data?.attempts).toHaveLength(2));expect(await db.attempts.count()).toBe(2);
});
it('includes local writes made while waiting for a remote GET in the atomic merge',async()=>{
 const {db,manager}=create(),remote=new Remote(),entered=deferred(),release=deferred();remote.add('remote');
 const read=remote.read.getMockImplementation()!;remote.read.mockImplementationOnce(async()=>{entered.resolve();await release.promise;return read();});
 const connecting=manager.connect(config,'fixture-secret',remote);await entered.promise;await recordAttempt(attempt('during-read'),db);release.resolve();await connecting;
 expect(remote.data?.attempts.map(a=>a.id)).toEqual(['during-read','remote']);expect(await db.attempts.count()).toBe(2);
});
it('does not duplicate a commit when GitHub saved the file but its response was lost',async()=>{
 const {db,manager}=create(),remote=new Remote();await recordAttempt(attempt('local'),db);
 const write=remote.write.getMockImplementation()!;remote.write.mockImplementationOnce(async(data,sha)=>{await write(data,sha);throw new SyncError('response lost',true);});
 await manager.connect(config,'fixture-secret',remote);await vi.waitFor(()=>expect(manager.getSnapshot().pending).toBe(false));
 expect(remote.write).toHaveBeenCalledTimes(1);expect(remote.data?.attempts).toHaveLength(1);
});
it('pulls changes from another device when the browser regains focus even with no local edits',async()=>{
 const events=new EventTarget();vi.stubGlobal('window',events);
 const {db,manager}=create(),remote=new Remote();manager.start();await manager.connect(config,'fixture-secret',remote);remote.add('other-device');
 events.dispatchEvent(new Event('focus'));await vi.waitFor(async()=>expect(await db.attempts.count()).toBe(1));expect(manager.getSnapshot().pending).toBe(false);
});
it('continues learning offline and retries on the browser online event',async()=>{
 let online=false;const events=new EventTarget();vi.stubGlobal('window',events);
 const {db,manager}=create(()=>online),remote=new Remote();manager.start();await recordAttempt(attempt('offline'),db);await manager.connect(config,'fixture-secret',remote);
 expect(remote.read).not.toHaveBeenCalled();expect(manager.getSnapshot().error).toContain('离线');
 online=true;events.dispatchEvent(new Event('online'));await vi.waitFor(()=>expect(remote.data?.attempts).toHaveLength(1));expect(remote.inspect).toHaveBeenCalledTimes(1);expect(manager.getSnapshot().error).toBe('');
});
it('automatically retries transient failures but stops on invalid credentials without losing local data',async()=>{
 const {db,manager}=create(),remote=new Remote();await recordAttempt(attempt('kept'),db);
 remote.read.mockRejectedValueOnce(new SyncError('网络失败',true));await manager.connect(config,'fixture-secret',remote);
 expect(manager.getSnapshot().pending).toBe(true);await vi.waitFor(()=>expect(remote.data?.attempts).toHaveLength(1));
 remote.read.mockRejectedValue(new SyncError('令牌过期（401）'));await manager.syncNow();const reads=remote.read.mock.calls.length;
 await new Promise(r=>setTimeout(r,90));manager.wake();expect(remote.read).toHaveBeenCalledTimes(reads);expect(await db.attempts.count()).toBe(1);
 expect(manager.getSnapshot()).toMatchObject({pending:true,error:'令牌过期（401）'});
});
it('does not write or mutate local history on malformed remote files',async()=>{
 const {db,manager}=create(),remote=new Remote();await recordAttempt(attempt('local'),db);const before=await backup(db);
 remote.read.mockRejectedValue(new SyncError('远端格式错误'));await manager.connect(config,'fixture-secret',remote);
 expect(remote.write).not.toHaveBeenCalled();expect(await backup(db)).toEqual(before);expect(manager.getSnapshot().pending).toBe(true);
});
it('pauses uploads and resumes accumulated changes; disconnect prevents an in-flight write',async()=>{
 const {db,manager}=create(),remote=new Remote();manager.start();await manager.connect(config,'fixture-secret',remote);remote.write.mockClear();
 manager.setEnabled(false);await recordAttempt(attempt('paused'),db);await new Promise(r=>setTimeout(r,70));expect(remote.write).not.toHaveBeenCalled();
 manager.setEnabled(true);await vi.waitFor(()=>expect(remote.data?.attempts).toHaveLength(1));
 const entered=deferred(),release=deferred(),read=remote.read.getMockImplementation()!;
 remote.read.mockImplementationOnce(async()=>{entered.resolve();await release.promise;return read();});
 const syncing=manager.syncNow();await entered.promise;manager.disconnect();const count=remote.write.mock.calls.length;release.resolve();await syncing;
 expect(remote.write).toHaveBeenCalledTimes(count);expect(manager.getSnapshot().connected).toBe(false);
});
it('reconnects while a cancelled request is still settling and accepts new credentials',async()=>{
 const {manager}=create(),oldRemote=new Remote(),newRemote=new Remote(),entered=deferred(),release=deferred();
 oldRemote.read.mockImplementationOnce(async()=>{entered.resolve();await release.promise;return {data:null,sha:undefined};});
 const previous=manager.connect(config,'old-fixture',oldRemote);await entered.promise;await manager.connect(config,'new-fixture',newRemote);
 expect(newRemote.write).toHaveBeenCalledTimes(1);release.resolve();await previous;expect(oldRemote.write).not.toHaveBeenCalled();expect(manager.getSnapshot().connected).toBe(true);
});
