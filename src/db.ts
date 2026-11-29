import Dexie, { type Table } from 'dexie';
import { questionSchema,type Attempt,type Review,type Note,type Exam,type Study,type Question } from './models';
import { grade,objective } from './engine';
import { backupSchema,personalSchema,mergePersonal,rebuildReviews,historyKey,nextTimestamp,canonical,type PersonalData } from './personalData';
export class LearningDB extends Dexie {
 attempts!:Table<Attempt,string>; reviews!:Table<Review,string>; notes!:Table<Note,string>; exams!:Table<Exam,string>; imported!:Table<Question,string>; study!:Table<Study,string>;
 constructor(name='autolab-learning'){super(name);this.version(1).stores({attempts:'id,questionId,at,mode',reviews:'questionId,due,errors',notes:'questionId',exams:'id,started',imported:'id,chapterId',study:'id,at'});}
}
export const db=new LearningDB();
export async function patchNote(questionId:string,patch:Partial<Pick<Note,'text'|'favorite'|'flag'>>,database=db){
 await database.transaction('rw',database.notes,async()=>{
  const stored=await database.notes.get(questionId),note:Note={questionId,favorite:false,text:'',flag:'',...stored},fieldTimes={...stored?.fieldTimes};
  for(const key of ['favorite','text','flag'] as const)if(patch[key]!==undefined){Object.assign(note,{[key]:patch[key]});fieldTimes[key]=nextTimestamp(fieldTimes[key]);}
  await database.notes.put({...note,fieldTimes});
 });
}
export async function toggleFavorite(questionId:string,database=db){await database.transaction('rw',database.notes,async()=>{const stored=await database.notes.get(questionId);await patchNote(questionId,{favorite:!stored?.favorite},database);});}
export async function recordAttempt(attempt:Attempt,database=db){await database.transaction('rw',[database.attempts,database.reviews],async()=>{
 if(await database.attempts.get(attempt.id))return;await database.attempts.add(attempt);
 const history=await database.attempts.where('questionId').equals(attempt.questionId).toArray();
 const review=rebuildReviews(history)[0];if(review)await database.reviews.put(review);
});}
export async function patchAttemptReason(id:string,reason:string,database=db){await database.transaction('rw',database.attempts,async()=>{const a=await database.attempts.get(id);if(a)await database.attempts.update(id,{reason,updatedAt:nextTimestamp(a.updatedAt,a.at)});});}
export async function setReviewMastered(questionId:string,value:boolean,database=db){await database.transaction('rw',[database.attempts,database.reviews],async()=>{
 const review=await database.reviews.get(questionId);if(!review)return;
 const history=await database.attempts.where('questionId').equals(questionId).toArray();
 await database.reviews.put({...review,mastered:value,manual:{value,updatedAt:nextTimestamp(review.manual?.updatedAt),basedOn:historyKey(history)}});
});}
export async function saveExamAnswer(id:string,questionId:string,answers:string[],database=db){await database.transaction('rw',database.exams,async()=>{const exam=await database.exams.get(id);if(!exam||exam.finished||Date.now()>exam.deadline)return;await database.exams.update(id,{answers:{...exam.answers,[questionId]:answers},answerTimes:{...exam.answerTimes,[questionId]:nextTimestamp(exam.answerTimes?.[questionId],exam.started)},updatedAt:nextTimestamp(exam.updatedAt,exam.started)});});}
export async function finishExam(id:string,questions:Question[],database=db,now=Date.now()){
 await database.transaction('rw',[database.exams,database.attempts,database.reviews],async()=>{const exam=await database.exams.get(id);if(!exam||exam.finished!==undefined)return;const at=Math.min(now,exam.deadline);await database.exams.update(id,{finished:at,committed:true,updatedAt:nextTimestamp(exam.updatedAt,exam.started)});for(const questionId of exam.questionIds){const q=(exam.snapshot??questions).find(q=>q.id===questionId);if(q&&objective(q))await recordAttempt({id:id+'-'+questionId,questionId,answers:exam.answers[questionId]??[],correct:grade(q,exam.answers[questionId]??[]),at,seconds:Math.max(0,Math.round((at-exam.started)/1000/exam.questionIds.length)),mode:'exam',reason:''},database);}});
}
export async function selfGradeExam(id:string,questionId:string,correct:boolean,database=db){await database.transaction('rw',[database.exams,database.attempts,database.reviews],async()=>{const exam=await database.exams.get(id);if(!exam?.finished||exam.selfScores[questionId]!==undefined)return;await database.exams.update(id,{selfScores:{...exam.selfScores,[questionId]:correct},scoreTimes:{...exam.scoreTimes,[questionId]:nextTimestamp(exam.scoreTimes?.[questionId],exam.started)},updatedAt:nextTimestamp(exam.updatedAt,exam.started)});await recordAttempt({id:id+'-'+questionId,questionId,answers:exam.answers[questionId]??[],correct,at:Date.now(),seconds:0,mode:'self',reason:'考试开放题自评'},database);});}
export const personalTables=['attempts','reviews','notes','exams','study'] as const;
export async function readPersonal(database=db):Promise<PersonalData>{
 return database.transaction('r',personalTables.map(n=>database.table(n)),async()=>personalSchema.parse({format:'autolab-personal',version:1,...Object.fromEntries(await Promise.all(personalTables.map(async n=>[n,await database.table(n).toArray()]))) }));
}
/** Merge in a single transaction AFTER the remote read: concurrent local writes cannot be lost. */
export async function mergeIntoLocal(remote:PersonalData,database=db):Promise<PersonalData>{
 return database.transaction('rw',personalTables.map(n=>database.table(n)),async()=>{
  const local=await readPersonal(database),merged=mergePersonal(local,remote);
  for(const name of personalTables){
   const old=new Map((await database.table(name).toArray()).map(row=>[row.id??row.questionId,row]));
   if(name==='reviews'){
    const keep=new Set(merged.reviews.map(r=>r.questionId));
    await database.reviews.bulkDelete([...old.keys()].filter(key=>!keep.has(key)));
   }
   const rows=merged[name].map(row=>name==='exams'&&old.get((row as Exam).id)?.snapshot?{...row,snapshot:old.get((row as Exam).id).snapshot}:row);
   const changed=rows.filter(row=>canonical(row)!==canonical(old.get('id' in row?row.id:row.questionId)));
   if(changed.length)await database.table(name).bulkPut(changed);
  }
  return merged;
 });
}
export async function backup(database=db){return database.transaction('r',database.tables,async()=>backupSchema.parse({version:1,...Object.fromEntries(await Promise.all(['attempts','reviews','notes','exams','imported','study'].map(async n=>[n,await database.table(n).toArray()]))) }));}
export async function restore(value:unknown,database=db){
 const parsed=backupSchema.parse(value),remote=personalSchema.parse({...parsed,format:'autolab-personal'});
 await database.transaction('rw',database.tables,async()=>{
  await mergeIntoLocal(remote,database);
  // Question snapshots remain local backup data and never enter the sync document.
  for(const exam of parsed.exams)if(exam.snapshot&&!(await database.exams.get(exam.id))?.snapshot)await database.exams.update(exam.id,{snapshot:exam.snapshot});
  await database.imported.bulkPut(parsed.imported);
 });
}
export async function importQuestions(value:unknown,database=db){const questions=questionSchema.array().parse(value);if(new Set(questions.map(q=>q.id)).size!==questions.length)throw new Error('导入文件包含重复 ID');await database.imported.bulkPut(questions);return questions.length;}
export function download(name:string,value:unknown,format='application/json'){const content=typeof value==='string'?value:JSON.stringify(value,null,2);const url=URL.createObjectURL(new Blob([content],{type:format}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
export function csv(attempts:Attempt[]){const quote=(s:unknown)=>`"${String(s).replace(/"/g,'""')}"`;return '\uFEFF'+[['id','questionId','answers','correct','at','seconds','mode','reason'],...attempts.map(a=>[a.id,a.questionId,a.answers.join('|'),a.correct,new Date(a.at).toISOString(),a.seconds,a.mode,a.reason])].map(row=>row.map(quote).join(',')).join('\r\n');}
