import { describe,it,expect } from 'vitest';
import { practiceAction,practiceQueue,followingQuestion,type PracticeState } from './practice';
const ready:PracticeState={editing:false,busy:false,optionCount:4,submitted:false,correct:false,revealed:false,objective:true,hasAnswer:true,canNext:true};
describe('practice Enter workflow',()=>{
 it('submits once, then advances only after a correct persisted result',()=>{
  expect(practiceAction({key:'Enter'},ready)).toEqual({kind:'submit'});
  expect(practiceAction({key:'Enter'},{...ready,busy:true})).toEqual({kind:'none'});
  expect(practiceAction({key:'Enter'},{...ready,submitted:true,correct:true})).toEqual({kind:'next'});
  expect(practiceAction({key:'Enter'},{...ready,submitted:true,correct:false})).toEqual({kind:'none'});
 });
 it('does not skip on held Enter, composing input, modifiers or note editing',()=>{
  const correct={...ready,submitted:true,correct:true};
  for(const key of [{key:'Enter',repeat:true},{key:'Enter',isComposing:true},{key:'Enter',ctrlKey:true},{key:'Enter',metaKey:true},{key:'Enter',altKey:true},{key:'Enter',shiftKey:true},{key:'Enter',defaultPrevented:true}])expect(practiceAction(key,correct)).toEqual({kind:'none'});
  expect(practiceAction({key:'Enter'},{...correct,editing:true})).toEqual({kind:'none'});
 });
 it('keeps the final explanation visible and does not resubmit or wrap around',()=>{
  expect(practiceAction({key:'Enter'},{...ready,submitted:true,correct:true,canNext:false})).toEqual({kind:'complete'});
  expect(followingQuestion('b',['a','b'])).toBeUndefined();
  expect(followingQuestion('missing',['a','b'])).toBeUndefined();
 });
 it('does not score answers viewed directly or submit an empty/open response',()=>{
  expect(practiceAction({key:'Enter'},{...ready,revealed:true})).toEqual({kind:'none'});
  expect(practiceAction({key:'Enter'},{...ready,hasAnswer:false})).toEqual({kind:'none'});
  expect(practiceAction({key:'Enter'},{...ready,objective:false})).toEqual({kind:'none'});
  expect(practiceAction({key:'Enter'},{...ready,objective:false,submitted:true,correct:true})).toEqual({kind:'next'});
 });
 it('selects valid numeric choices only before submission or reveal',()=>{
  expect(practiceAction({key:'2'},ready)).toEqual({kind:'choose',index:1});
  expect(practiceAction({key:'5'},ready)).toEqual({kind:'none'});
  expect(practiceAction({key:'1'},{...ready,revealed:true})).toEqual({kind:'none'});
  expect(practiceAction({key:'Escape'},ready)).toEqual({kind:'close'});
 });
 it('preserves filtered/random queues and supplies a chapter queue for direct links',()=>{
  expect(practiceQueue('b',['c','b','a'],['a','b','c'])).toEqual(['c','b','a']);
  expect(practiceQueue('b',[],['a','b','c'])).toEqual(['a','b','c']);
  expect(practiceQueue('b',['a'],['a','b','c'],['c','b'])).toEqual(['c','b']);
  expect(followingQuestion('b',['c','b','a'])).toBe('a');
  expect(practiceQueue('a',['a','deleted','c'],['a','c'],undefined,new Set(['a','c']))).toEqual(['a','c']);
 });
});
