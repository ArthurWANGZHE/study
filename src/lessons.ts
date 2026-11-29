/** Independent teaching documents; the question bank is only used for follow-up practice. */
const files=import.meta.glob('../docs/learning/ch*.md',{eager:true,query:'?raw',import:'default'});
export const lessonDocuments:Record<string,string>=Object.fromEntries(Object.entries(files).map(([path,text])=>[path.split('/').at(-1)!.replace('.md',''),text as string]));

export function lessonSections(markdown:string){
 let fence='';
 const sections:{title:string;line:number}[]=[];
 markdown.split(/\r?\n/).forEach((text,index)=>{
  const delimiter=text.match(/^\s*(`{3,}|~{3,})/);
  if(delimiter){if(!fence)fence=delimiter[1][0];else if(delimiter[1][0]===fence)fence='';return;}
  if(!fence&&text.startsWith('## '))sections.push({title:text.slice(3).trim(),line:index+1});
 });
 return sections;
}
export const lessonAnchor=(chapterId:string,line:number)=>`lesson-${chapterId}-${line}`;
export function completeLearningHandbook(){
 return '# 第06–14章 · 汽车电子通信、诊断与升级学习手册\n\n先理解知识和示例，再进入章节练习。具体接口以文中注明的版本与项目配置为准。\n\n'+Object.entries(lessonDocuments).sort(([a],[b])=>a.localeCompare(b)).map(([,text])=>text).join('\n\n---\n\n');
}
