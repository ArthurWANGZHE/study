import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { copyFileSync,mkdirSync,writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Plugin } from 'vite';

const baseParts=(process.env.PAGES_BASE_PATH??'/').split('/').filter(Boolean);
const base=baseParts.length?`/${baseParts.join('/')}/`:'/';
function copyQuestionBank():Plugin {
 let root='',outDir='';
 return {name:'copy-editable-bank',apply:'build',
  configResolved(config){root=config.root;outDir=resolve(root,config.build.outDir);},
  closeBundle(){mkdirSync(outDir,{recursive:true});copyFileSync(resolve(root,'question_bank.json'),resolve(outDir,'question_bank.json'));writeFileSync(resolve(outDir,'.nojekyll'),'');}
 };
}
export default defineConfig({base,plugins:[react(),tailwindcss(),copyQuestionBank()],test:{environment:'node'},
 server:{host:'127.0.0.1',proxy:{'/api':'http://127.0.0.1:8000'}},
 build:{chunkSizeWarningLimit:1200,rollupOptions:{output:{manualChunks(id){
  if(id.endsWith('/question_bank.json'))return 'question-bank';
  if(id.includes('/data/chapters/'))return 'questions-'+id.split('/').at(-1)?.replace('.json','');
  if(id.includes('/node_modules/recharts/'))return 'charts';
  if(id.includes('/node_modules/katex/'))return 'formulas';
  if(id.includes('/node_modules/dexie'))return 'local-db';
  if(id.includes('/node_modules/react'))return 'react-core';
 }}}}
});
