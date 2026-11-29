import { z } from 'zod';
import { questionSchema, type Attempt, type Review, type Note, type Exam } from './models';
import { nextReview } from './engine';

const time=z.number().finite().nonnegative();
const id=z.string().min(1);
const attemptSchema=z.object({id,questionId:id,answers:z.array(z.string()),correct:z.boolean(),at:time,seconds:time,mode:z.enum(['practice','exam','self']),reason:z.string(),updatedAt:time.optional()});
const reviewSchema=z.object({questionId:id,firstWrong:time,lastWrong:time,errors:z.number().int().nonnegative(),streak:z.number().int().nonnegative(),due:time,mastered:z.boolean(),manual:z.object({value:z.boolean(),updatedAt:time,basedOn:z.string()}).optional()});
const noteSchema=z.object({questionId:id,favorite:z.boolean(),text:z.string(),flag:z.string(),fieldTimes:z.object({favorite:time.optional(),text:time.optional(),flag:time.optional()}).optional()});
const examSchema=z.object({id,title:z.string(),questionIds:z.array(id),answers:z.record(z.array(z.string())),selfScores:z.record(z.boolean()),started:time,deadline:time,finished:time.optional(),committed:z.boolean().optional(),updatedAt:time.optional(),answerTimes:z.record(time).optional(),scoreTimes:z.record(time).optional()});
const studySchema=z.object({id,at:time,seconds:time,chapterId:z.string()});
const tables={attempts:z.array(attemptSchema),reviews:z.array(reviewSchema),notes:z.array(noteSchema),exams:z.array(examSchema),study:z.array(studySchema).default([])};
// Whitelists deliberately exclude credentials, configuration, textbooks and question snapshots.
export const personalSchema=z.object({format:z.literal('autolab-personal'),version:z.literal(1),...tables});
export const backupSchema=z.object({version:z.literal(1),...tables,exams:z.array(examSchema.extend({snapshot:questionSchema.array().optional()})),imported:questionSchema.array()});
export type PersonalData=z.infer<typeof personalSchema>;
export const emptyPersonal=():PersonalData=>({format:'autolab-personal',version:1,attempts:[],reviews:[],notes:[],exams:[],study:[]});

/** Object keys and table ordering must not affect comparisons or tie breaking. */
export function canonical(value:unknown):string {
 if(Array.isArray(value))return '['+value.map(canonical).join(',')+']';
 if(value!==null&&typeof value==='object')return '{'+Object.entries(value).filter(([,v])=>v!==undefined).sort(([a],[b])=>compare(a,b)).map(([k,v])=>JSON.stringify(k)+':'+canonical(v)).join(',')+'}';
 return JSON.stringify(value)??'null';
}
const compare=(a:string,b:string)=>a<b?-1:a>b?1:0;
function winner<T>(a:T,b:T,at=0,bt=0):T{return at===bt?(canonical(a)>=canonical(b)?a:b):at>bt?a:b;}
function union<T>(a:T[],b:T[],key:(v:T)=>string,merge:(a:T,b:T)=>T):T[]{
 const out=new Map<string,T>();for(const item of [...a,...b]){const k=key(item),old=out.get(k);out.set(k,old===undefined?item:merge(old,item));}
 return [...out.entries()].sort(([a],[b])=>compare(a,b)).map(([,v])=>v);
}
export function historyKey(attempts:Attempt[]){return canonical([...attempts].sort((a,b)=>compare(a.id,b.id)).map(a=>[a.id,a.at,a.correct]));}
export function rebuildReviews(attempts:Attempt[],previous:Review[]=[]):Review[]{
 const rebuilt=new Map<string,Review>(),groups=new Map<string,Attempt[]>();
 for(const a of [...attempts].sort((a,b)=>a.at-b.at||compare(a.id,b.id))){
  const group=groups.get(a.questionId)??[];group.push(a);groups.set(a.questionId,group);
  const next=nextReview(rebuilt.get(a.questionId),a);if(next)rebuilt.set(a.questionId,next);
 }
 for(const r of rebuilt.values()){
  const basedOn=historyKey(groups.get(r.questionId)??[]);
  const choices=previous.filter(p=>p.questionId===r.questionId).flatMap(p=>{
   if(p.manual)return p.manual.basedOn===basedOn?[p.manual]:[];
   // Preserve manual mastery in legacy backups only when their derived history still matches.
   return p.errors===r.errors&&p.streak===r.streak&&p.lastWrong===r.lastWrong&&p.due===r.due&&p.mastered!==r.mastered?[{value:p.mastered,updatedAt:0,basedOn}]:[];
  });
  const manual=choices.reduce<Review['manual']>((a,b)=>a?winner(a,b,a.updatedAt,b.updatedAt):b,undefined);
  if(manual){r.manual=manual;r.mastered=manual.value;}
 }
 return [...rebuilt.values()].sort((a,b)=>compare(a.questionId,b.questionId));
}
function mergeNote(a:Note,b:Note):Note {
 const result:Note={questionId:a.questionId,favorite:false,text:'',flag:''},times:NonNullable<Note['fieldTimes']>={};
 for(const key of ['favorite','text','flag'] as const){
  const at=a.fieldTimes?.[key]??0,bt=b.fieldTimes?.[key]??0;
  Object.assign(result,{[key]:winner(a[key],b[key],at,bt)});
  if(at||bt)times[key]=Math.max(at,bt);
 }
 if(Object.keys(times).length)result.fieldTimes=times;
 return result;
}
function mergeExam(a:Exam,b:Exam):Exam {
 const metadata=(e:Exam)=>({id:e.id,title:e.title,questionIds:e.questionIds,started:e.started,deadline:e.deadline});
 const result:Exam={...winner(metadata(a),metadata(b)),answers:{},selfScores:{}};
 if(a.updatedAt!==undefined||b.updatedAt!==undefined)result.updatedAt=Math.max(a.updatedAt??a.started,b.updatedAt??b.started);
 for(const [field,clock] of [['answers','answerTimes'],['selfScores','scoreTimes']] as const){
  const values:Record<string,unknown>={},times:Record<string,number>={};
  for(const key of new Set([...Object.keys(a[field]),...Object.keys(b[field])])){
   const hasA=Object.hasOwn(a[field],key),hasB=Object.hasOwn(b[field],key);
   const at=a[clock]?.[key]??a.started,bt=b[clock]?.[key]??b.started;
   values[key]=!hasA?b[field][key]:!hasB?a[field][key]:winner(a[field][key],b[field][key],at,bt);
   if((hasA&&a[clock]?.[key]!==undefined)||(hasB&&b[clock]?.[key]!==undefined))times[key]=hasA?(hasB?Math.max(at,bt):at):bt;
  }
  Object.assign(result,{[field]:values});if(Object.keys(times).length)result[clock]=times;
 }
 const finished=[a.finished,b.finished].filter((v):v is number=>v!==undefined);
 if(finished.length)result.finished=Math.min(...finished); // A submitted exam never becomes active again.
 if(a.committed!==undefined||b.committed!==undefined)result.committed=Boolean(a.committed||b.committed);
 return result;
}
export function mergePersonal(a:PersonalData,b:PersonalData):PersonalData {
 const attempts=union(a.attempts,b.attempts,a=>a.id,(a,b)=>winner(a,b,a.updatedAt??a.at,b.updatedAt??b.at));
 return {format:'autolab-personal',version:1,attempts,reviews:rebuildReviews(attempts,[...a.reviews,...b.reviews]),notes:union(a.notes,b.notes,n=>n.questionId,mergeNote),exams:union(a.exams,b.exams,e=>e.id,mergeExam),study:union(a.study,b.study,s=>s.id,(a,b)=>winner(a,b))};
}
export function parsePersonal(value:unknown):PersonalData {
 const data=personalSchema.parse(value);
 for(const [name,key] of [['attempts','id'],['reviews','questionId'],['notes','questionId'],['exams','id'],['study','id']] as const){
  const ids=data[name].map(row=>String((row as unknown as Record<string,unknown>)[key]));
  if(new Set(ids).size!==ids.length)throw Error('同步文件存在重复 ID');
 }
 return mergePersonal(emptyPersonal(),data);
}
export function nextTimestamp(...previous:(number|undefined)[]){return Math.max(Date.now(),...previous.map(t=>(t??0)+1));}
