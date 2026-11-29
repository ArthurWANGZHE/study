/** Build-time deployment settings; Pages never writes server-side files. */
export const STATIC_MODE=import.meta.env.VITE_STATIC_MODE==='true';

export function sitePath(path:string,base=import.meta.env.BASE_URL){
 return `${base.endsWith('/')?base:base+'/'}${path.replace(/^\/+/, '')}`;
}

export async function replaceServerQuestionBank(value:unknown){
 if(STATIC_MODE)throw Error('线上题库请在 GitHub 仓库中修改并提交，自动部署后生效。');
 const response=await fetch(sitePath('api/question-bank'),{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(value)});
 if(!response.ok){
  let detail='写入题库失败，请在 Python 本地服务中操作';
  try {const data=await response.json() as {detail?:string};if(data.detail)detail=data.detail;}catch{/* Static hosts may return HTML for missing endpoints. */}
  throw Error(detail);
 }
}
