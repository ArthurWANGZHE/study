import { describe,it,expect } from 'vitest';
import { parseEditableBank,editableExport,activeTypes } from './editableBank';
import { builtInQuestions,activeCatalog } from './catalog';
import { assemble } from './engine';
const draft={id:'user-can-001',chapterId:'ch07',type:'boolean',difficulty:2,question:'ACK 是否等同业务完成？',answers:['B'],explanation:'链路层确认与目标应用的业务执行结果属于不同层级，不能直接等同。',optionExplanations:{A:'链路层并不证明应用执行。',B:'必须观察对应业务响应和执行结果。'}};
describe('single editable question-bank file',()=>{
 it('normalizes compact objects and default true/false choices',()=>{
  const parsed=parseEditableBank({version:'1.1.0',questions:[draft]});
  expect(parsed.questions[0]).toMatchObject({id:draft.id,type:'boolean',correctAnswers:['B'],verificationStatus:'needs_review',subchapterId:'ch07-s1'});
  expect(parsed.questions[0].options).toEqual([{id:'A',text:'正确'},{id:'B',text:'错误'}]);
 });
 it('normalizes unverified drafts without admitting them to formal exams',()=>{
  const normalized=parseEditableBank([{...draft,verificationStatus:'unverified'}]).questions[0];
  expect(normalized.verificationStatus).toBe('needs_review');
  expect(activeCatalog([normalized])).toHaveLength(1);
  expect(assemble([normalized],1,[],[1,2,3,4,5])).toEqual([]);
  expect(()=>parseEditableBank([{...draft,verificationStatus:'unknown-status'}])).toThrow();
 });
 it('allows only the requested three types in all active catalog paths',()=>{
  expect(Object.keys(activeTypes)).toEqual(['single','multiple','boolean']);
  expect(builtInQuestions.every(q=>q.type in activeTypes)).toBe(true);
  expect(()=>parseEditableBank([{...draft,type:'short'}])).toThrow('仅支持');
 });
 it('rejects duplicate IDs and invalid answer cardinality before replacing data',()=>{
  expect(()=>parseEditableBank([draft,draft])).toThrow('重复 id');
  expect(()=>parseEditableBank([{...draft,answers:['C']}])).toThrow();
  expect(()=>parseEditableBank([{...draft,type:'single',options:{A:'正确',B:'错误'},answers:['A','B']}])).toThrow('恰好一个');
  expect(()=>parseEditableBank([{...draft,type:'multiple',options:{A:'正确',B:'错误'},answers:['A']}])).toThrow();
  expect(()=>parseEditableBank([{...draft,type:'multiple',options:{A:'正确',B:'错误'},answers:['A','A']}])).toThrow('不能重复');
 });
 it('requires complete option reasons and sources for verified entries',()=>{
  expect(()=>parseEditableBank([{...draft,optionExplanations:{A:'yes'}}])).toThrow();
  expect(()=>parseEditableBank([{...draft,verificationStatus:'verified'}])).toThrow('参考来源');
 });
 it('deleting a question also prunes its incoming practice links',()=>{
  const first={...draft,relatedQuestionIds:['other']},other={...draft,id:'other'};
  expect(parseEditableBank([first,other]).questions[0].relatedQuestionIds).toEqual(['other']);
  const after=parseEditableBank([first]).questions;
  expect(after[0].relatedQuestionIds).toEqual([]);
  expect(activeCatalog(after).map(q=>q.id)).toEqual([draft.id]);
 });
 it('roundtrips a full bank using the same editable file format',()=>{
  const sample=builtInQuestions.slice(0,10).map(q=>({...q,relatedQuestionIds:[]}));
  expect(parseEditableBank(editableExport(sample)).questions).toEqual(sample);
 });
});
