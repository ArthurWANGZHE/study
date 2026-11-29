import { useEffect,useId,useState,type ReactNode } from 'react';
import katex from 'katex';
import type { Question } from './models';
import { types } from './models';
import { objective } from './engine';
import { chapterName } from './catalog';
export function Empty({children}:{children:ReactNode}){return <div className="empty">{children}</div>;}
export function Badge({children,tone=''}:{children:ReactNode;tone?:string}){return <span className={`badge ${tone}`}>{children}</span>;}
export function Formula({value}:{value:string}){return <div className="formula" dangerouslySetInnerHTML={{__html:katex.renderToString(value,{throwOnError:false,displayMode:true,trust:false})}}/>;}
export function Diagram({value}:{value:string}){
 const id=useId().replace(/:/g,''),[svg,setSvg]=useState(''),[error,setError]=useState(false);
 useEffect(()=>{let cancelled=false;void import('mermaid').then(async({default:m})=>{m.initialize({startOnLoad:false,securityLevel:'strict',theme:'neutral'});const result=await m.render('diagram'+id,value);if(!cancelled)setSvg(result.svg);}).catch(()=>setError(true));return()=>{cancelled=true;};},[value,id]);
 return error?<pre>{value}</pre>:<div className="diagram" dangerouslySetInnerHTML={{__html:svg}}/>;
}
export function QuestionBody({q}:{q:Question}){return <><div className="row wrap"><Badge>L{q.difficulty}</Badge><Badge>{types[q.type]}</Badge><span className="muted">{chapterName(q.chapterId)} · {q.id}</span>{q.verificationStatus==='needs_review'&&<Badge tone="amber">待技术复核 · 不用于正式考试</Badge>}</div><h2>{q.title}</h2><p className="question-text">{q.question}</p>{q.codeBlock&&<pre><code>{q.codeBlock}</code></pre>}{q.traceData&&<pre>{typeof q.traceData==='string'?q.traceData:JSON.stringify(q.traceData,null,2)}</pre>}{q.packetData&&<pre>{typeof q.packetData==='string'?q.packetData:JSON.stringify(q.packetData,null,2)}</pre>}{q.diagram&&<Diagram value={q.diagram}/>}</>;}
export function AnswerInput({q,value,onChange,disabled=false}:{q:Question;value:string[];onChange:(v:string[])=>void;disabled?:boolean}){
 if(q.options.length)return <div className="options">{q.options.map((o,i)=><button disabled={disabled} key={o.id} className={`option ${value.includes(o.id)?'selected':''}`} onClick={()=>onChange(q.type==='multiple'?value.includes(o.id)?value.filter(x=>x!==o.id):[...value,o.id]:[o.id])}><span className="option-key">{String.fromCharCode(65+i)}</span><span>{o.text}</span><span className="option-indicator">{value.includes(o.id)?'✓':''}</span></button>)}</div>;
 return <label className="field full">{objective(q)?q.type==='calculation'?'数值答案（题目指定单位）':'填写答案':'记录你的分析；交卷后对照评分点自评'}<textarea rows={objective(q)?2:6} disabled={disabled} value={value[0]??''} onChange={e=>onChange([e.target.value])} placeholder={objective(q)?'请输入答案':'写出推理、证据与验证步骤…'}/></label>;
}
export function Explanation({q,userAnswers,correct,onRelated}:{q:Question;userAnswers?:string[];correct?:boolean;onRelated?:(id:string)=>void}){
 const display=(answers:string[])=>answers.map(a=>q.options.find(o=>o.id===a)?.text??a).join('；');
 return <section className="explanation"><div className="row wrap"><h3>答案与解析</h3>{correct!==undefined&&<Badge tone={correct?'green':'red'}>{correct?'回答正确':'需要复习'}</Badge>}</div>{userAnswers&&<p><b>你的答案：</b>{display(userAnswers)||'未作答'}</p>}<p><b>参考答案：</b>{display(q.correctAnswers)}</p><h4>核心知识与原理</h4><p>{q.explanation}</p>{q.calculationFormula&&<Formula value={q.calculationFormula}/ >}{q.options.length>0&&<><h4>逐项分析</h4><div className="option-analysis">{q.options.map(o=><p key={o.id}><Badge tone={q.correctAnswers.includes(o.id)?'green':''}>{o.id}</Badge> {q.optionExplanations[o.id]}</p>)}</div></>}{q.scoringRubric&&<><h4>关键评分点（请据实自评）</h4><ul>{q.scoringRubric.map(r=><li key={r}>{r}</li>)}</ul></>}<h4>工程应用</h4><p>{q.engineeringContext}</p><h4>常见误区</h4><ul>{q.commonMistakes.map(m=><li key={m}>{m}</li>)}</ul><h4>技术术语</h4>{q.terminology.map(t=><p key={t.term}><b>{t.term}</b> · {t.fullName}<br/><span className="muted">{t.definition}</span></p>)}<h4>依据与延伸阅读</h4>{q.references.map(r=><a className="reference" target="_blank" rel="noreferrer" key={r.url} href={r.url}>{r.title} ↗</a>)}<h4>建议复习</h4><div className="row wrap">{q.knowledgePointIds.map(p=><Badge key={p}>{p}</Badge>)}{onRelated&&q.relatedQuestionIds.map(id=><button key={id} onClick={()=>onRelated(id)}>相关练习 {id}</button>)}</div></section>;
}
