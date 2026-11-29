import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { BookOpen,Download } from 'lucide-react';
import { chapters,chapterName } from './catalog';
import { download } from './db';
import type { Question } from './models';
import { Badge } from './ui';
import { lessonDocuments,lessonSections,lessonAnchor,completeLearningHandbook } from './lessons';
import './learning.css';

export function LearningArticle({chapterId,markdown}:{chapterId:string;markdown:string}){
 return <div className="learning-prose"><Markdown remarkPlugins={[remarkGfm]} skipHtml components={{
  h2:({node,children,...props})=><h2 {...props} id={lessonAnchor(chapterId,node?.position?.start.line??0)}>{children}</h2>,
  table:({children})=><div className="learning-table" tabIndex={0} role="region" aria-label="知识点表格"><table>{children}</table></div>,
  a:({href,children,title})=><a href={href} title={title} target={href?.startsWith('http')?'_blank':undefined} rel={href?.startsWith('http')?'noreferrer':undefined}>{children}</a>
 }}>{markdown}</Markdown></div>;
}

export default function LearnPage({qs,chapter,setChapter,open}:{qs:Question[];chapter:string;setChapter:(s:string)=>void;open:(s:string,ids?:string[])=>void}){
 const c=chapters.find(c=>c.id===chapter)??chapters[5];
 const markdown=lessonDocuments[c.id],sections=lessonSections(markdown??''),items=qs.filter(q=>q.chapterId===c.id);
 const available=chapters.filter(c=>lessonDocuments[c.id]);
 function choose(id:string){setChapter(id);window.scrollTo({top:0,behavior:'instant'});}
 return <div className="learning-layout document-layout">
  <aside className="panel lesson-nav document-nav" aria-label="学习文档导航">
   <h3><BookOpen size={18}/>章节学习文档</h3>
   <label className="field">选择章节<select aria-label="学习章节" value={c.id} onChange={e=>choose(e.target.value)}>{chapters.map(c=><option value={c.id} key={c.id}>{String(c.number).padStart(2,'0')} {c.title}{lessonDocuments[c.id]?' · 文档已就绪':''}</option>)}</select></label>
   <p className="caption muted">前置：{c.prerequisites.map(chapterName).join('、')||'无'}</p>
   {markdown?<nav aria-label="本章目录"><h4>本章目录</h4>{sections.map(s=><a key={s.line} href={`#${lessonAnchor(c.id,s.line)}`}>{s.title}</a>)}<a href="#chapter-practice">学后练习</a></nav>:<p className="caption muted">本次先完成第06–14章系统文档。</p>}
   <details className="other-learning-chapters"><summary>第06–14章学习路径</summary>{available.map(next=><button key={next.id} aria-current={c.id===next.id?'page':undefined} className={c.id===next.id?'active':''} onClick={()=>choose(next.id)}>{String(next.number).padStart(2,'0')} · {next.title}</button>)}</details>
  </aside>
  <div className="learning-main" key={c.id}>
   <section className="panel learning-intro">
    <div className="row between wrap"><Badge tone="blue">先学知识 · 再做练习</Badge><span className="caption muted">第{String(c.number).padStart(2,'0')}章 · {c.en}</span></div>
    <p>先沿目录理解概念、接口和工作流程，再通过示例与故障排查建立工程判断。练习安排在正文之后。</p>
    {markdown&&<div className="row wrap"><button onClick={()=>download(`${c.id}-${c.title}.md`,markdown,'text/markdown;charset=utf-8')}><Download size={16}/>下载本章文档</button><button onClick={()=>download('第06-14章学习手册.md',completeLearningHandbook(),'text/markdown;charset=utf-8')}><Download size={16}/>下载九章手册</button><span className="caption muted">{sections.length} 个小节</span></div>}
   </section>
   <article className="panel learning-document" aria-label={`${c.title}学习正文`}>
    {markdown?<LearningArticle chapterId={c.id} markdown={markdown}/>:<><h2>{c.title}</h2><p>本章的独立学习文档尚未编写。你可以先从本次已完成的通信基础、车载网络与诊断升级文档开始。</p><div className="row wrap">{available.map(next=><button key={next.id} onClick={()=>choose(next.id)}>{String(next.number).padStart(2,'0')} {next.title}</button>)}</div></>}
   </article>
   <section className="panel chapter-practice" id="chapter-practice">
    <h2>学后练习</h2><p className="muted">先用正文末尾的自检清单复述关键知识，再独立作答，最后查看解析。</p>
    {items.length?<><button className="primary" onClick={()=>open(items[0].id,items.map(q=>q.id))}>开始本章练习 · {items.length} 题</button><details><summary>选择一道关联练习</summary>{items.map(q=><button className="related-question" key={q.id} onClick={()=>open(q.id,items.map(q=>q.id))}>{q.title}<Badge>L{q.difficulty}</Badge></button>)}</details></>:<p>本章暂无练习题，正文可独立学习。</p>}
    <div className="row between wrap chapter-reading-nav">{c.number>6&&c.number<=14&&<button onClick={()=>choose(`ch${String(c.number-1).padStart(2,'0')}`)}>上一章：{chapterName(`ch${String(c.number-1).padStart(2,'0')}`)}</button>}{c.number>=6&&c.number<14&&<button onClick={()=>choose(`ch${String(c.number+1).padStart(2,'0')}`)}>下一章：{chapterName(`ch${String(c.number+1).padStart(2,'0')}`)}</button>}</div>
   </section>
  </div>
 </div>;
}
