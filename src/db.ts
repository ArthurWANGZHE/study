import Dexie, { type Table } from 'dexie';
import { z } from 'zod';
import { questionSchema,type Attempt,type Review,type Note,type Exam,type Study,type Question } from './models';
import { nextReview,grade,objective } from './engine';
export class LearningDB extends Dexie {
 attempts!:Table<Attempt,string>; reviews!:Table<Review,string>; notes!:Table<Note,string>; exams!:Table<Exam,string>; imported!:Table<Question,string>; study!:Table<Study,string>;
 constructor(name='autolab-learning'){super(name);this.version(1).stores({attempts:'id,questionId,at,mode',reviews:'questionId,due,errors',notes:'questionId',exams:'id,started',imported:'id,chapterId',study:'id,at'});}
}
export const db=new LearningDB();
export async function patchNote(questionId:string,patch:Partial<Omit<Note,'questionId'>>,database=db){await database.transaction('rw',database.notes,async()=>{const stored=await database.notes.get(questionId);await database.notes.put({questionId,favorite:false,text:'',flag:'',...stored,...patch});});}
export async function toggleFavorite(questionId:string,database=db){await database.transaction('rw',database.notes,async()=>{const stored=await database.notes.get(questionId);await database.notes.put({questionId,favorite:!stored?.favorite,text:stored?.text??'',flag:stored?.flag??''});});}
const attemptSchema=z.object({id:z.string(),questionId:z.string(),answers:z.array(z.string()),correct:z.boolean(),at:z.number().nonnegative(),seconds:z.number().nonnegative(),mode:z.enum(['practice','exam','self']),reason:z.string()});
const backupSchema=z.object({version:z.literal(1),attempts:z.array(attemptSchema),reviews:z.array(z.object({questionId:z.string(),firstWrong:z.number(),lastWrong:z.number(),errors:z.number().int().nonnegative(),streak:z.number().int().nonnegative(),due:z.number(),mastered:z.boolean()})),notes:z.array(z.object({questionId:z.string(),favorite:z.boolean(),text:z.string(),flag:z.string()})),exams:z.array(z.object({id:z.string(),title:z.string(),questionIds:z.array(z.string()),answers:z.record(z.array(z.string())),selfScores:z.record(z.boolean()),started:z.number(),deadline:z.number(),finished:z.number().optional(),committed:z.boolean().optional(),snapshot:questionSchema.array().optional()})),imported:questionSchema.array(),study:z.array(z.object({id:z.string(),at:z.number(),seconds:z.number().nonnegative(),chapterId:z.string()})).default([])});
export async function recordAttempt(attempt:Attempt,database=db){await database.transaction('rw',[database.attempts,database.reviews],async()=>{if(await database.attempts.get(attempt.id))return;await database.attempts.add(attempt);const review=nextReview(await database.reviews.get(attempt.questionId),attempt);if(review)await database.reviews.put(review);});}
export async function saveExamAnswer(id:string,questionId:string,answers:string[],database=db){await database.transaction('rw',database.exams,async()=>{const exam=await database.exams.get(id);if(!exam||exam.finished||Date.now()>exam.deadline)return;await database.exams.update(id,{answers:{...exam.answers,[questionId]:answers}});});}
export async function finishExam(id:string,questions:Question[],database=db,now=Date.now()){
 await database.transaction('rw',[database.exams,database.attempts,database.reviews],async()=>{const exam=await database.exams.get(id);if(!exam||exam.finished!==undefined)return;const at=Math.min(now,exam.deadline);await database.exams.update(id,{finished:at,committed:true});for(const questionId of exam.questionIds){const q=(exam.snapshot??questions).find(q=>q.id===questionId);if(q&&objective(q))await recordAttempt({id:id+'-'+questionId,questionId,answers:exam.answers[questionId]??[],correct:grade(q,exam.answers[questionId]??[]),at,seconds:Math.max(0,Math.round((at-exam.started)/1000/exam.questionIds.length)),mode:'exam',reason:''},database);}});
}
export async function selfGradeExam(id:string,questionId:string,correct:boolean,database=db){await database.transaction('rw',[database.exams,database.attempts,database.reviews],async()=>{const exam=await database.exams.get(id);if(!exam?.finished||exam.selfScores[questionId]!==undefined)return;await database.exams.update(id,{selfScores:{...exam.selfScores,[questionId]:correct}});await recordAttempt({id:id+'-'+questionId,questionId,answers:exam.answers[questionId]??[],correct,at:Date.now(),seconds:0,mode:'self',reason:'考试开放题自评'},database);});}
export async function backup(database=db){return {version:1,...Object.fromEntries(await Promise.all(['attempts','reviews','notes','exams','imported','study'].map(async n=>[n,await database.table(n).toArray()]))) };}
export async function restore(value:unknown,database=db){const parsed=backupSchema.parse(value);await database.transaction('rw',database.tables,async()=>{
 const oldReviews=await database.reviews.toArray();
 for(const n of ['attempts','notes','exams','imported','study'] as const)await database.table(n).bulkPut(parsed[n]);
 const all=await database.attempts.toArray(),rebuilt=new Map<string,Review>();
 for(const a of all.sort((a,b)=>a.at-b.at)){const next=nextReview(rebuilt.get(a.questionId),a);if(next)rebuilt.set(a.questionId,next);}
 for(const review of rebuilt.values()){
 const matching=[...oldReviews,...parsed.reviews].filter(r=>r.questionId===review.questionId&&r.streak===review.streak&&r.errors===review.errors&&r.lastWrong===review.lastWrong&&r.due===review.due);
 if(matching.length)review.mastered=matching.at(-1)!.mastered;
 }
 await database.reviews.clear();await database.reviews.bulkPut([...rebuilt.values()]);
 });}
export async function importQuestions(value:unknown,database=db){const questions=questionSchema.array().parse(value);if(new Set(questions.map(q=>q.id)).size!==questions.length)throw new Error('导入文件包含重复 ID');await database.imported.bulkPut(questions);return questions.length;}
export function download(name:string,value:unknown,format='application/json'){const content=typeof value==='string'?value:JSON.stringify(value,null,2);const url=URL.createObjectURL(new Blob([content],{type:format}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
export function csv(attempts:Attempt[]){const quote=(s:unknown)=>`"${String(s).replace(/"/g,'""')}"`;return '\uFEFF'+[['id','questionId','answers','correct','at','seconds','mode','reason'],...attempts.map(a=>[a.id,a.questionId,a.answers.join('|'),a.correct,new Date(a.at).toISOString(),a.seconds,a.mode,a.reason])].map(row=>row.map(quote).join(',')).join('\r\n');}
