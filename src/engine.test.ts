import { describe,it,expect } from 'vitest';
import { grade,mastery,nextReview,assemble,remaining,filterBank,questionStats } from './engine';
import { questionSchema,type Attempt,type Question,type Exam } from './models';
import { builtInQuestions } from './catalog';
const q=builtInQuestions[0];
const a=(correct:boolean,at=0):Attempt=>({id:String(at),questionId:q.id,answers:[],correct,at,seconds:1,mode:'practice',reason:''});
describe('question bank schema',()=>{it('validates every real question, IDs and references',()=>{expect(new Set(builtInQuestions.map(q=>q.id)).size).toBe(builtInQuestions.length);for(const item of builtInQuestions){expect(questionSchema.safeParse(item).success).toBe(true);for(const id of item.relatedQuestionIds)expect(builtInQuestions.some(q=>q.id===id)).toBe(true);}});});
describe('scoring',()=>{
 it('scores single and exact multiple sets',()=>{expect(grade(q,q.correctAnswers)).toBe(true);const m={...q,type:'multiple',correctAnswers:['B','D']} as Question;expect(grade(m,['D','B'])).toBe(true);expect(grade(m,['B'])).toBe(false);expect(grade(m,['B','D','C'])).toBe(false);expect(grade(m,['B','B'])).toBe(false);});
 it('rejects blank numeric answers and handles explicit tolerance',()=>{const c={...q,type:'calculation',numericAnswer:0,tolerance:.01} as Question;expect(grade(c,[''])).toBe(false);expect(grade(c,['0.005'])).toBe(true);expect(grade(c,['0.1'])).toBe(false);expect(grade(c,['NaN'])).toBe(false);});
 it('normalizes accepted fill aliases without fuzzy scoring',()=>{const f={...q,type:'fill',correctAnswers:['CAN FD','CAN-FD']} as Question;expect(grade(f,[' can  fd '])).toBe(true);expect(grade(f,['CAN'])).toBe(false);});
});
describe('spaced review and mastery',()=>{
 it('records first error, advances intervals and resets on relapse',()=>{const d=86400000,r=nextReview(undefined,a(false,100))!;expect(r.due).toBe(100+d);const r2=nextReview(r,a(true,200))!;expect(r2.due).toBe(200+3*d);const r3=nextReview(r2,a(true,300))!,r4=nextReview(r3,a(true,400))!;expect(r4.mastered).toBe(true);const reset=nextReview(r4,a(false,500))!;expect(reset.mastered).toBe(false);expect(reset.firstWrong).toBe(100);expect(reset.lastWrong).toBe(500);expect(reset.errors).toBe(2);expect(reset.due).toBe(500+d);});
 it('does not treat a single completion as mastery, decays over time',()=>{expect(mastery([a(false)],0)).toBe(0);expect(mastery([a(true)],0)).toBeLessThan(80);expect(mastery([a(true,0),a(true,1),a(true,2)],2)).toBe(100);expect(mastery([a(true,0),a(true,1),a(true,2)],60*86400000)).toBeLessThan(30);});
 it('permits recovery after an initial wrong answer',()=>{expect(mastery([a(false,0),...Array.from({length:10},(_,i)=>a(true,i+1))],10)).toBe(100);});
 it('uses chronological first attempts and unique completion',()=>{const s=questionStats([q],[a(true,2),a(false,1)]);expect(s.firstAccuracy).toBe(0);expect(s.accuracy).toBe(50);expect(s.done).toBe(1);});
});
describe('filtering and timed exams',()=>{
 it('excludes unverified questions, respects chapters and unique limits',()=>{const list=assemble([...builtInQuestions,{...q,id:'unverified',verificationStatus:'needs_review'}],10,[q.chapterId],[1,2,3,4,5]);expect(list).toHaveLength(10);expect(list.every(x=>x.chapterId===q.chapterId&&x.verificationStatus==='verified')).toBe(true);expect(new Set(list.map(x=>x.id)).size).toBe(10);});
 it('does not extend absolute deadline on reload',()=>{const e={deadline:100000} as Exam;expect(remaining(e,99000)).toBe(1);expect(remaining(e,120000)).toBe(0);});
 it('combines chapter and done/favorite/wrong filters',()=>{const other=builtInQuestions.find(x=>x.chapterId!==q.chapterId)!;expect(filterBank([q,other],[a(false)],[],{chapter:q.chapterId,status:'wrong'})).toEqual([q]);expect(filterBank([q,other],[a(false)],[],{status:'todo'})).toEqual([other]);expect(filterBank([q,other],[],[{questionId:q.id,favorite:true}],{status:'favorite'})).toEqual([q]);});
});
