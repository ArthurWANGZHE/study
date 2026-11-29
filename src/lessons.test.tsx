import { describe,it,expect } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import LearnPage,{ LearningArticle } from './LearnPage';
import { builtInQuestions } from './catalog';
import { lessonDocuments,lessonSections,lessonAnchor,completeLearningHandbook } from './lessons';

describe('independent learning documents',()=>{
 it('provides all nine requested chapters without requiring questions',()=>{
  for(const id of Array.from({length:9},(_,i)=>`ch${String(i+6).padStart(2,'0')}`))expect(lessonDocuments[id]).toBeTruthy();
  for(const text of Object.values(lessonDocuments)){
   expect(text.length).toBeGreaterThan(2500);
   expect(lessonSections(text).length).toBeGreaterThanOrEqual(10);
   expect(text).toMatch(/\]\(https:\/\//);
  }
  expect(completeLearningHandbook()).toContain(lessonDocuments.ch06);
  expect(completeLearningHandbook()).toContain(lessonDocuments.ch14);
 });
 it('connects the reading outline to rendered headings, tables and code',()=>{
  const source='# 标题\n\n## 工作流程\n\n| 字段 | 含义 |\n|---|---|\n| Length | 长度 |\n\n```text\n## 代码中的文本不是目录\n```\n\n## 排查\n';
  const sections=lessonSections(source);
  expect(sections.map(s=>s.title)).toEqual(['工作流程','排查']);
  const html=renderToStaticMarkup(<LearningArticle chapterId="ch06" markdown={source}/>);
  for(const section of sections)expect(html).toContain(`id="${lessonAnchor('ch06',section.line)}"`);
  expect(html).toContain('<table>');
  expect(html).toContain('<pre><code');
 });
 it('renders document text safely without executing embedded HTML or unsafe links',()=>{
  const html=renderToStaticMarkup(<LearningArticle chapterId="ch06" markdown={'## 正文\n\n<script>alert(1)</script>\n\n[链接](javascript:alert)\n'}/>);
  expect(html).not.toContain('<script>');
  expect(html).not.toContain('href="javascript:');
 });
 it('places independent teaching text before questions and does not expose answer explanations',()=>{
  const question={...builtInQuestions.find(q=>q.chapterId==='ch06')!,title:'题目顺序检查标记'};
  const html=renderToStaticMarkup(<LearnPage qs={[question]} chapter="ch06" setChapter={()=>{}} open={()=>{}}/>);
  expect(html.indexOf('<article')).toBeGreaterThan(0);
  expect(html.indexOf(question.title)).toBeGreaterThan(html.indexOf('</article>'));
  expect(html).not.toContain('答案与解析');
 });
});
