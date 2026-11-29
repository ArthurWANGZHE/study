import type { Attempt, Question, Review, Exam } from './models';
const DAY=86400000;
export const normalize=(s:string)=>s.trim().toLowerCase().replace(/\s+/g,' ');
export function objective(q:Question){return q.options.length>0||q.type==='fill'||q.type==='calculation';}
export function grade(q:Question,answers:string[]){
 if(q.type==='calculation'){const n=Number(answers[0]);return Boolean(answers[0]?.trim())&&Number.isFinite(n)&&Math.abs(n-(q.numericAnswer??NaN))<=(q.tolerance??1e-6);}
 if(q.type==='fill')return answers.length===1&&q.correctAnswers.some(a=>normalize(a)===normalize(answers[0]));
 return answers.length===q.correctAnswers.length&&new Set(answers).size===answers.length&&answers.every(a=>q.correctAnswers.includes(a));
}
export function nextReview(previous:Review|undefined,attempt:Attempt):Review|undefined {
 if(!previous&&attempt.correct)return undefined;
 const streak=attempt.correct?(previous?.streak??0)+1:0;
 return {questionId:attempt.questionId,firstWrong:previous?.firstWrong??attempt.at,lastWrong:attempt.correct?(previous?.lastWrong??attempt.at):attempt.at,errors:(previous?.errors??0)+(attempt.correct?0:1),streak,due:attempt.at+[1,3,7,14,30][Math.min(streak,4)]*DAY,mastered:streak>=3};
}
export function mastery(attempts:Attempt[],now=Date.now()){
 if(!attempts.length)return 0;
 const sorted=[...attempts].sort((a,b)=>a.at-b.at),recent=sorted.slice(-5),last=sorted.at(-1)!;
 const accuracy=recent.filter(a=>a.correct).length/recent.length;
 let streak=0; for(let i=sorted.length-1;i>=0&&sorted[i].correct;i--)streak++;
 const decay=Math.pow(0.97,Math.max(0,(now-last.at)/DAY));
 const firstOrRecovery=sorted[0].correct?15:Math.min(streak/3,1)*15;
 return Math.round((firstOrRecovery+accuracy*45+Math.min(streak/3,1)*40)*decay);
}
export function questionStats(qs:Question[],attempts:Attempt[]){
 const ids=new Set(qs.map(q=>q.id)),a=attempts.filter(a=>ids.has(a.questionId)),done=new Set(a.map(x=>x.questionId));
 const first=[...done].map(id=>a.filter(x=>x.questionId===id).sort((x,y)=>x.at-y.at)[0]);
 return {done:done.size,total:qs.length,accuracy:a.length?Math.round(a.filter(x=>x.correct).length/a.length*100):0,firstAccuracy:first.length?Math.round(first.filter(x=>x.correct).length/first.length*100):0,mastery:qs.length?Math.round(qs.reduce((n,q)=>n+mastery(a.filter(x=>x.questionId===q.id)),0)/qs.length):0};
}
export function shuffle<T>(items:T[],random= Math.random){const out=[...items];for(let i=out.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[out[i],out[j]]=[out[j],out[i]];}return out;}
export function assemble(qs:Question[],count:number,chapters:string[],levels:number[],wrongIds?:Set<string>,random=Math.random){return shuffle(qs.filter(q=>q.verificationStatus==='verified'&&(!chapters.length||chapters.includes(q.chapterId))&&levels.includes(q.difficulty)&&(!wrongIds||wrongIds.has(q.id))),random).slice(0,Math.max(1,count));}
export function remaining(exam:Exam,now=Date.now()){return Math.max(0,Math.ceil((exam.deadline-now)/1000));}
export function localDate(at:number){const d=new Date(at);return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;}
export function streakDays(attempts:{at:number}[],now=Date.now()) {const dates=new Set(attempts.map(a=>localDate(a.at)));let n=0;const d=new Date(now);if(!dates.has(localDate(+d)))d.setDate(d.getDate()-1);while(dates.has(localDate(+d))){n++;d.setDate(d.getDate()-1);}return n;}
export function filterBank(qs:Question[],attempts:Attempt[],notes:{questionId:string;favorite:boolean}[],f:{chapter?:string;subchapter?:string;point?:string;level?:string;type?:string;status?:string;search?:string;mastery?:string;tag?:string}){
 return qs.filter(q=>{const a=attempts.filter(x=>x.questionId===q.id),last=[...a].sort((x,y)=>y.at-x.at)[0];return (!f.chapter||q.chapterId===f.chapter)&&(!f.subchapter||q.subchapterId===f.subchapter)&&(!f.point||q.knowledgePointIds.includes(f.point))&&(!f.level||q.difficulty===+f.level)&&(!f.type||q.type===f.type)&&(!f.search||`${q.title} ${q.question} ${q.tags.join(' ')} ${q.knowledgePointIds.join(' ')}`.toLowerCase().includes(f.search.toLowerCase()))&&(!f.tag||q.tags.includes(f.tag))&&(!f.mastery||(f.mastery==='high'?mastery(a)>=80:mastery(a)<80))&&(!f.status||f.status==='done'&&!!last||f.status==='todo'&&!last||f.status==='wrong'&&last?.correct===false||f.status==='correct'&&last?.correct===true||f.status==='favorite'&&notes.some(n=>n.questionId===q.id&&n.favorite));});
}
