import { questionSchema,type Question } from './models';
export const activeTypes={single:'单选题',multiple:'多选题',boolean:'判断题'} as const;
export const isActiveQuestion=(q:Question)=>q.type in activeTypes;
type Row=Record<string,unknown>;
const object=(v:unknown):v is Row=>!!v&&typeof v==='object'&&!Array.isArray(v);
export function parseEditableBank(value:unknown):{version:string;questions:Question[]}{
 if(object(value)&&value.version!==undefined&&typeof value.version!=='string')throw Error('version 必须是字符串');
 const version=object(value)&&typeof value.version==='string'?value.version:'1.1.0';
 const rows=Array.isArray(value)?value:object(value)?value.questions:undefined;
 if(!Array.isArray(rows))throw Error('题库必须是 {"version":"1.1.0","questions":[...]} 或题目数组');
 const questions=rows.map((row,index)=>{
  if(!object(row))throw Error(`第 ${index+1} 道题必须是 JSON 对象`);
  if(row.references!==undefined&&!Array.isArray(row.references))throw Error(`${row.id??index+1}：references 必须是数组`);
  if(row.version!==undefined&&typeof row.version!=='string')throw Error(`${row.id??index+1}：version 必须是字符串`);
  if(typeof row.type!=='string'||!(row.type in activeTypes))throw Error(`${row.id??index+1}：仅支持 single、multiple、boolean`);
  const rawOptions=row.options??(row.type==='boolean'?{A:'正确',B:'错误'}:undefined);
  const options=object(rawOptions)?Object.entries(rawOptions).map(([id,text])=>({id,text})):rawOptions;
  const title=row.title??(typeof row.question==='string'?row.question.slice(0,40):undefined);
  const references=Array.isArray(row.references)?row.references.map(r=>typeof r==='string'?{title:r,url:r}:r):[];
  // Imported drafts may use the conventional alias; never promote them to verified.
  const verificationStatus=row.verificationStatus==='unverified'?'needs_review':row.verificationStatus??'needs_review';
  const normalized={...row,title,options,correctAnswers:row.answers??row.correctAnswers,
   subchapterId:row.subchapterId??`${row.chapterId}-s1`,knowledgePointIds:row.knowledgePoints??row.knowledgePointIds??[title],
   engineeringContext:row.engineeringContext??row.explanation,commonMistakes:row.commonMistakes??[],terminology:row.terminology??[],
   references,relatedQuestionIds:row.relatedQuestionIds??[],tags:row.tags??[],estimatedTime:row.estimatedTime??60,
   version:row.version??version,verificationStatus};
  const parsed=questionSchema.safeParse(normalized);
  if(!parsed.success)throw Error(`${row.id??`第${index+1}题`}：${parsed.error.issues.map(i=>`${i.path.join('.')} ${i.message}`).join('；')}`);
  const q=parsed.data;
  if(q.options.length<2||q.options.length>8)throw Error(`${q.id}：选项数量须为 2–8`);
  if(q.type==='boolean'&&q.options.length!==2)throw Error(`${q.id}：判断题必须恰好两个选项`);
  if(q.type!=='multiple'&&q.correctAnswers.length!==1)throw Error(`${q.id}：单选和判断必须恰好一个正确答案`);
  return q;
 });
 const ids=new Set(questions.map(q=>q.id));
 if(ids.size!==questions.length)throw Error('题库存在重复 id，请保留唯一且稳定的题号');
 // Deleting one object must not force the author to edit all incoming links.
 return {version,questions:questions.map(q=>({...q,relatedQuestionIds:q.relatedQuestionIds.filter(id=>ids.has(id))}))};
}
export function editableExport(questions:Question[],version='1.1.0'){
 return {version,questions:questions.filter(isActiveQuestion).map(q=>{
  const {options,correctAnswers,knowledgePointIds,...other}=q;
  return {...other,options:Object.fromEntries(options.map(o=>[o.id,o.text])),answers:correctAnswers,knowledgePoints:knowledgePointIds};
 })};
}
