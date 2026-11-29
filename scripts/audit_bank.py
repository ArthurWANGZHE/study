"""Validate the authoritative, manually editable three-type bank."""
import json
import math
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.bank import read_bank
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
TARGETS=[100,150,200,200,200,150,250,250,180,180,120,250,180,180,150,150,120,150,120,220]
def main():
 errors=[];warnings=[]
 try:payload=read_bank(ROOT/'question_bank.json')
 except (ValueError,OSError) as exc:
  print('INVALID question_bank.json:',exc);return 1
 rows=payload['questions'];ids={q['id'] for q in rows}
 stems=Counter(re.sub(r'[\s，。！？、,.!?；;：:【】]+','',q['question']).lower() for q in rows)
 errors += ['duplicate stem: '+s for s,n in stems.items() if n>1]
 for q in rows:
  if len({o['text'].strip() for o in q['options']})!=len(q['options']):errors.append(q['id']+': duplicate option text')
  if len(q['explanation'])<20: warnings.append(q['id']+': explanation shorter than 20 characters')
  for ref in q['references']:
   if not isinstance(ref,dict):errors.append(q['id']+': invalid reference');continue
   u=urlparse(ref.get('url',''))
   if u.scheme not in ('http','https') or not u.netloc:errors.append(q['id']+': invalid reference URL')
 similar=[]
 for i,q in enumerate(rows):
  for other in rows[i+1:]:
   a,b=q['question'],other['question']
   if min(len(a),len(b))/max(len(a),len(b))<.88:continue
   ratio=SequenceMatcher(None,a,b,autojunk=False).ratio()
   if ratio>=.88:similar.append(dict(a=q['id'],b=other['id'],similarity=round(ratio,3)))
 if similar:warnings.append(f'{len(similar)} high-similarity pairs >=0.88 need review')
 counts=Counter(q['chapterId'] for q in rows);levels=Counter(q['difficulty'] for q in rows)
 for l,target in enumerate((.3,.3,.25,.12,.03),1):
  if rows and abs(levels[l]/len(rows)-target)>.1:warnings.append(f'L{l} differs from suggested share by >10 percentage points')
 positions=Counter(q['correctAnswers'][0] for q in rows if q['type']=='single')
 if positions and max(positions.values())/sum(positions.values())>.4:warnings.append('Single answer position exceeds 40%')
 # Independent numerical models for the explicitly authored choice calculations.
 byid={q['id']:q for q in rows};checks=[]
 import ipaddress
 net=ipaddress.IPv4Network('192.0.2.128/26')
 models={
  'ch07-054':{f'线上占用为{2000*150} bit/s',f'估算平均负载为{2000*150/500000*100:g}%'},
  'ch08-054':{f'网络地址为{net.network_address}',f'广播地址为{net.broadcast_address}'},
  'ch13-054':{f'FF之后还剩{20-6} byte',f'需要{math.ceil((20-6)/7)}个CF承载剩余数据'},
  'ch18-054':{f'按串行相加已使用{sum([180,60,20])} ms',f'在题设下剩余预算为{300-sum([180,60,20])} ms'},
  'ch13-052':{'正确' if 0x02^0xFD==0xFF else '错误'}}
 for identity,statements in models.items():
  if identity not in byid:continue # Author may deliberately delete a question.
  expected={o['id'] for o in byid[identity]['options'] if o['text'] in statements}
  passed=len(expected)==len(statements) and set(byid[identity]['correctAnswers'])==expected
  checks.append(dict(id=identity,passed=passed,computedAnswers=sorted(expected)))
  if not passed:errors.append(identity+': independent calculation mismatch')
 report=dict(version=payload['version'],total=len(rows),verified=sum(q['verificationStatus']=='verified' for q in rows),statusCounts=dict(Counter(q['verificationStatus'] for q in rows)),batchR03Count=sum('-r03-' in q['id'] for q in rows),chapters=dict(sorted(counts.items())),types=dict(Counter(q['type'] for q in rows)),difficulty=dict(sorted(levels.items())),singleAnswerPositions=dict(sorted(positions.items())),errors=errors,warnings=warnings,similarPairs=similar,choiceCalculationChecks=checks,note='Active bank only: single/multiple/boolean. Historical chapter files are archival authoring sources and are not counted or loaded by the app. verified means author-reviewed sources/explicit teaching assumptions, not independent certification.')
 (ROOT/'reports').mkdir(exist_ok=True)
 (ROOT/'reports'/'question-bank-quality.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 lines=['# Question bank status','',f'Active file: question_bank.json · version {payload["version"]} · **{len(rows)} questions**.','',f'Author-checked: {report["verified"]}; needs_review: {len(rows)-report["verified"]}. Only checked questions enter formal exams.','', 'Only single choice, multiple choice and true/false are active. Historical chapter files are archived and are not counted.','', 'Requested chapter targets total 3500 (the original prose says 3300).','', '| Chapter | Target | Active | Checked | Pending | Remaining |','|---|---:|---:|---:|---:|---:|']
 for i,target in enumerate(TARGETS,1):
  chapter=f'ch{i:02}';checked=sum(q['chapterId']==chapter and q['verificationStatus']=='verified' for q in rows);lines.append(f'| {chapter} | {target} | {counts[chapter]} | {checked} | {counts[chapter]-checked} | {max(0,target-counts[chapter])} |')
 lines+=['',f'Errors: {len(errors)}; warnings: {len(warnings)}.', '', 'Types: '+str(report['types']), '', 'Difficulty: '+str(report['difficulty']), '', *['- '+w for w in warnings], '', 'Edit question_bank.json directly; see 题库维护指南.md. Stable IDs preserve history. Full target expansion and independent expert review remain pending.']
 (ROOT/'QUESTION_BANK_STATUS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print(json.dumps({k:report[k] for k in ('total','verified','types','difficulty','errors','warnings','similarPairs','choiceCalculationChecks')},ensure_ascii=False,indent=2))
 return int(bool(errors))
if __name__=='__main__':raise SystemExit(main())
