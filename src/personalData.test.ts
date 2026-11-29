import 'fake-indexeddb/auto';
import Dexie from 'dexie';
import { afterEach, expect, it } from 'vitest';
import { LearningDB, backup, restore, recordAttempt, patchNote, setReviewMastered, readPersonal, mergeIntoLocal } from './db';
import { emptyPersonal, mergePersonal, parsePersonal, canonical } from './personalData';
import type { Attempt, Exam } from './models';
import { builtInQuestions } from './catalog';
const databases:LearningDB[]=[];
const create=()=>{const d=new LearningDB('sync-data-'+crypto.randomUUID());databases.push(d);return d;};
afterEach(async()=>{for(const db of databases.splice(0))await db.delete();});
export const attempt=(id:string,at=1,correct=false):Attempt=>({id,questionId:'q',at,correct,answers:['中文🚘'],seconds:3,mode:'practice',reason:''});
const exam:Exam={id:'exam',title:'考试',questionIds:['q','r'],started:1,deadline:100,answers:{},selfScores:{}};

it('merges two devices without duplicating history or time and rebuilds review chronologically',()=>{
 const a={...emptyPersonal(),attempts:[attempt('wrong',1)],study:[{id:'s1',at:1,seconds:15,chapterId:'ch01'}]};
 const b={...emptyPersonal(),attempts:[attempt('wrong',1),attempt('c1',2,true),attempt('c2',3,true),attempt('c3',4,true)],study:[...a.study,{id:'s2',at:2,seconds:15,chapterId:'ch01'}]};
 const merged=mergePersonal(a,b);
 expect(merged.attempts).toHaveLength(4);expect(merged.reviews[0]).toMatchObject({errors:1,streak:3,mastered:true});
 expect(merged.study.reduce((n,s)=>n+s.seconds,0)).toBe(30);
 expect(mergePersonal(merged,b)).toEqual(merged);expect(mergePersonal(b,a)).toEqual(merged);
});
it('retains explicit unfavorite and empty note tombstones and merges independent fields',()=>{
 const a={...emptyPersonal(),notes:[{questionId:'q',favorite:true,text:'较新笔记',flag:'',fieldTimes:{favorite:10,text:30}}]};
 const b={...emptyPersonal(),notes:[{questionId:'q',favorite:false,text:'旧笔记',flag:'复核',fieldTimes:{favorite:20,text:10,flag:15}}]};
 const merged=mergePersonal(a,b);expect(merged.notes[0]).toMatchObject({favorite:false,text:'较新笔记',flag:'复核'});
 const cleared={...emptyPersonal(),notes:[{questionId:'q',favorite:false,text:'',flag:'',fieldTimes:{text:40,flag:40}}]};
 expect(mergePersonal(merged,cleared).notes[0]).toMatchObject({favorite:false,text:'',flag:''});
});
it('converges with equal timestamps and different arrival orders across three devices',()=>{
 const snapshots=['甲','乙','丙'].map((text,i)=>({...emptyPersonal(),attempts:[attempt('a'+i,1,i===1)],notes:[{questionId:'q',text,favorite:i===1,flag:'',fieldTimes:{text:10,favorite:10}}],exams:[{...exam,answers:{[text]:[text]},answerTimes:{[text]:10}}]}));
 const [a,b,c]=snapshots,merged=mergePersonal(mergePersonal(a,b),c);
 expect(mergePersonal(a,mergePersonal(c,b))).toEqual(merged);expect(mergePersonal(c,mergePersonal(a,b))).toEqual(merged);
 expect(mergePersonal(merged,merged)).toEqual(merged);
 expect(merged.reviews[0].errors).toBe(2);
});
it('merges exam answers per question, keeps completion, and selects the latest reason',()=>{
 const a={...emptyPersonal(),attempts:[attempt('same')],exams:[{...exam,answers:{q:['A']},answerTimes:{q:10},finished:60,committed:true}]};
 const b={...emptyPersonal(),attempts:[{...attempt('same'),reason:'更新原因',updatedAt:30}],exams:[{...exam,answers:{q:[],r:['B']},answerTimes:{q:20,r:20},selfScores:{r:true},scoreTimes:{r:25}}]};
 const merged=mergePersonal(a,b);expect(merged.exams[0]).toMatchObject({answers:{q:[],r:['B']},selfScores:{r:true},finished:60,committed:true});expect(merged.attempts[0].reason).toBe('更新原因');
 expect(mergePersonal(b,a)).toEqual(merged);
});
it('syncs explicit manual review state but invalidates it after another answer',async()=>{
 const db=create();await recordAttempt(attempt('wrong'),db);await setReviewMastered('q',true,db);
 const snapshot=await readPersonal(db),remote=create();await mergeIntoLocal(snapshot,remote);
 expect((await remote.reviews.get('q'))?.mastered).toBe(true);
 await recordAttempt(attempt('wrong2',2),remote);await mergeIntoLocal(snapshot,remote);
 expect(await remote.reviews.get('q')).toMatchObject({errors:2,mastered:false});
});
it('opens an actual version-1 database without migration or loss, preserving legacy backups',async()=>{
 const name='legacy-'+crypto.randomUUID(),old=new Dexie(name);
 old.version(1).stores({attempts:'id,questionId,at,mode',reviews:'questionId,due,errors',notes:'questionId',exams:'id,started',imported:'id,chapterId',study:'id,at'});
 await old.table('attempts').add(attempt('legacy'));await old.table('notes').add({questionId:'q',favorite:true,text:'旧笔记',flag:''});old.close();
 const db=new LearningDB(name);databases.push(db);await db.open();
 const b=await backup(db);expect(b.attempts[0].id).toBe('legacy');expect(b.notes[0].text).toBe('旧笔记');
 const target=create();await restore({...b,study:undefined},target);expect(await target.attempts.count()).toBe(1);
 await patchNote('q',{text:''},db);await restore(b,db);expect((await db.notes.get('q'))?.text).toBe('');
});
it('never includes credential/configuration fields or question material in sync data',async()=>{
 const db=create(),q=builtInQuestions[0];
 await db.notes.put({questionId:q.id,favorite:true,text:'中文',flag:'',token:'fixture-secret'} as never);
 await db.exams.put({...exam,snapshot:[q]});await db.imported.put(q);
 const b=await backup(db),snapshot=await readPersonal(db);
 expect(canonical(b)).not.toContain('fixture-secret');expect(canonical(snapshot)).not.toContain('snapshot');expect(canonical(snapshot)).not.toContain('imported');expect(b.exams[0].snapshot).toHaveLength(1);
 await restore({...b,token:'fixture-secret',config:{token:'fixture-secret'}},db);
 expect(canonical(await backup(db))).not.toContain('fixture-secret');
 await mergeIntoLocal({...snapshot,exams:[{...snapshot.exams[0],finished:80}]},db);expect((await db.exams.get('exam'))?.snapshot).toHaveLength(1);
});
it('rejects malformed or duplicate remote data before mutating local records',async()=>{
 const db=create();await recordAttempt(attempt('kept'),db);const before=await backup(db);
 expect(()=>parsePersonal({...emptyPersonal(),attempts:[attempt('x'),attempt('x')]})).toThrow('重复');
 expect(()=>parsePersonal({...emptyPersonal(),notes:[{questionId:'q',text:2}]})).toThrow();
 await expect(restore({...before,attempts:[{...attempt('x'),at:NaN}]},db)).rejects.toThrow();
 expect(await backup(db)).toEqual(before);
});
