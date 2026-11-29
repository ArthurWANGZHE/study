import { afterEach,beforeEach,describe,it,expect,vi } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';

beforeEach(()=>vi.resetModules());
afterEach(()=>{vi.unstubAllEnvs();vi.unstubAllGlobals();});
async function deployment(staticMode=false,base='/'){
 vi.stubEnv('VITE_STATIC_MODE',String(staticMode));vi.stubEnv('BASE_URL',base);
 return import('./deployment');
}
async function settingsHtml(){
 const {SettingsPage}=await import('./App');
 return renderToStaticMarkup(<SettingsPage qs={[]} attempts={[]} notes={[]} safe={async fn=>{await fn();}} notify={()=>{}} onBankChanged={()=>{}}/>);
}

describe('Pages deployment and local server compatibility',()=>{
 it('loads the catalog within either the root site or repository path',async()=>{
  const {sitePath}=await deployment(true,'/automotive-learning/');
  expect(sitePath('question_bank.json')).toBe('/automotive-learning/question_bank.json');
  expect(sitePath('/question_bank.json','/')).toBe('/question_bank.json');
  expect(sitePath('question_bank.json','/renamed-repo')).toBe('/renamed-repo/question_bank.json');
 });
 it('blocks all server bank writes in Pages builds',async()=>{
  const send=vi.fn();vi.stubGlobal('fetch',send);
  const {STATIC_MODE,replaceServerQuestionBank}=await deployment(true,'/repo/');
  expect(STATIC_MODE).toBe(true);
  await expect(replaceServerQuestionBank({questions:[]})).rejects.toThrow('GitHub');
  expect(send).not.toHaveBeenCalled();
 });
 it('retains local bank replacement and the server validation error',async()=>{
  const send=vi.fn().mockResolvedValueOnce({ok:true}).mockResolvedValueOnce({ok:false,json:async()=>({detail:'题目格式不正确'})});vi.stubGlobal('fetch',send);
  const {replaceServerQuestionBank}=await deployment(false);
  const data={version:'1.1.0',questions:[]};
  await replaceServerQuestionBank(data);
  expect(send).toHaveBeenCalledWith('/api/question-bank',expect.objectContaining({method:'PUT',body:JSON.stringify(data)}));
  await expect(replaceServerQuestionBank(data)).rejects.toThrow('题目格式不正确');
 });
 it('keeps backup recovery in Pages without presenting server import or Anaconda instructions',async()=>{
  await deployment(true,'/repo/');
  const html=await settingsHtml();
  expect(html).toContain('导出完整学习备份 JSON');
  expect(html).toContain('完整学习备份');
  expect(html).toContain('GitHub 仓库');
  expect(html).not.toContain('value="bank"');
  expect(html).not.toContain('保存后刷新网页即可生效');
  expect(html).not.toContain('conda activate');
 });
 it('keeps the local maintenance UI available in ordinary builds',async()=>{
  await deployment(false);
  const html=await settingsHtml();
  expect(html).toContain('value="bank"');
  expect(html).toContain('保存后刷新网页即可生效');
  expect(html).toContain('conda activate');
 });
});
