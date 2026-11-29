import type { ReactNode } from 'react';
function show(value:unknown):ReactNode{if(typeof value==='boolean')return <span className={value?'output-true':'muted'}>{value?'✓ 置位 / True':'未置位 / False'}</span>;if(value===null||value===undefined)return '—';if(Array.isArray(value))return <div className="output-values">{value.map((v,i)=><span key={i}>{typeof v==='object'?JSON.stringify(v):String(v)}</span>)}</div>;return String(value);}
export default function LabOutput({value}:{value:unknown}){
 if(Array.isArray(value))return <ol className="sequence-output">{value.map((v,i)=><li key={i}><span className="step-index">{i+1}</span><div>{v!==null&&typeof v==='object'?<dl>{Object.entries(v).map(([k,x])=><div key={k}><dt>{k}</dt><dd>{show(x)}</dd></div>)}</dl>:<code>{String(v)}</code>}</div></li>)}</ol>;
 if(value!==null&&typeof value==='object')return <dl className="output-table">{Object.entries(value).map(([key,v])=><div key={key}><dt>{key}</dt><dd>{key==='result'&&typeof v==='string'&&/^[01[\]]+$/.test(v)?<div className="bit-output">{(v.match(/\[[01]\]|[01]/g)??[]).map((bit,i)=><span key={i} className={bit.startsWith('[')?'stuff-bit':''}>{bit.replace(/[[\]]/g,'')}</span>)}</div>:show(v)}</dd></div>)}</dl>;
 return <p>{String(value)}</p>;
}
