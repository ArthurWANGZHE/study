/** Practice keyboard policy. Never reveal answers or navigate an active exam. */
export type PracticeKey = {
 key:string; repeat?:boolean; isComposing?:boolean; ctrlKey?:boolean;
 metaKey?:boolean; altKey?:boolean; shiftKey?:boolean; defaultPrevented?:boolean;
};
export type PracticeState = {
 editing:boolean; busy:boolean; optionCount:number; submitted:boolean;
 correct:boolean; revealed:boolean; objective:boolean; hasAnswer:boolean; canNext:boolean;
};
export type PracticeAction = {kind:'choose';index:number}|{kind:'none'|'close'|'submit'|'next'|'complete'};
export function practiceAction(key:PracticeKey,state:PracticeState):PracticeAction {
 if(state.editing||key.defaultPrevented||key.isComposing||key.ctrlKey||key.metaKey||key.altKey||key.shiftKey||key.repeat)return {kind:'none'};
 if(key.key==='Escape')return {kind:'close'};
 if(state.busy)return {kind:'none'};
 if(key.key==='Enter'){
  if(state.submitted)return {kind:state.correct?(state.canNext?'next':'complete'):'none'};
  return {kind:!state.revealed&&state.objective&&state.hasAnswer?'submit':'none'};
 }
 if(!state.submitted&&!state.revealed&&/^[1-9]$/.test(key.key)){
  const index=Number(key.key)-1;if(index<state.optionCount)return {kind:'choose',index};
 }
 return {kind:'none'};
}
export function practiceQueue(id:string,current:string[],chapterIds:string[],explicit?:string[],validIds?:ReadonlySet<string>){
 const candidates=(explicit??(current.includes(id)?current:chapterIds)).filter(id=>!validIds||validIds.has(id));
 return [...new Set(candidates.includes(id)?candidates:[id,...candidates])];
}
export function followingQuestion(id:string,queue:string[]){const index=queue.indexOf(id);return index>=0?queue[index+1]:undefined;}
