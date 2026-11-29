import { describe,it,expect } from 'vitest';
import { builtInQuestions } from './catalog';
import { parseEditableBank,activeTypes } from './editableBank';
import type { Question } from './models';

const files=import.meta.glob('../staging/r03-*.json',{eager:true,import:'default'});
const batchNames=new Set(['r03-power-can.json','r03-network-diagnostics.json','r03-systems-update.json']);
const staged=Object.entries(files).filter(([name])=>batchNames.has(name.split('/').at(-1)!));
const rows:unknown[]=staged.flatMap(([,value])=>Array.isArray(value)?value:(value as {questions:unknown[]}).questions);

// Question expansion is deferred while the requested learning documents are authored.
describe.skipIf(staged.length!==3)('R03 engineering content preview',()=>{
 it('validates authored staging files and the prospective catalog before append',()=>{
  expect(staged).toHaveLength(3);
  expect(rows).toHaveLength(240);
  const additions=parseEditableBank({version:'1.2.0',questions:rows}).questions;
  const currentIds=new Set(builtInQuestions.map(q=>q.id));
  const prospective=parseEditableBank({version:'1.2.0',questions:[...builtInQuestions,...additions.filter(q=>!currentIds.has(q.id))]});
  const ids=new Set(additions.map(q=>q.id));
  expect(prospective.questions.every(q=>q.type in activeTypes)).toBe(true);
  expect(new Set(additions.map(q=>q.id)).size).toBe(240);
  for(const value of rows){
   const q=value as Question;
   expect(q.type in activeTypes).toBe(true);
   // Existing links may intentionally disappear when the user deletes a question.
   for(const related of q.relatedQuestionIds??[])if(related.includes('-r03-'))expect(ids.has(related)).toBe(true);
  }
 });
 it('contains distinct choices and useful specific explanations',()=>{
  for(const q of parseEditableBank(rows).questions){
   expect(new Set(q.options.map(o=>o.text.trim())).size).toBe(q.options.length);
   expect(q.explanation.length).toBeGreaterThanOrEqual(30);
   expect(q.engineeringContext.length).toBeGreaterThanOrEqual(10);
   expect(q.options.every(o=>q.optionExplanations[o.id].trim().length>=8)).toBe(true);
   expect(q.knowledgePointIds.length).toBeGreaterThan(0);
  }
 });
});
