"""Check the nine independent teaching sources and record reviewable coverage."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]

def audit():
    chapters=[];errors=[]
    for number in range(6,15):
        path=ROOT/'docs'/'learning'/f'ch{number:02}.md'
        if not path.is_file():errors.append(f'{path.name}: missing');continue
        text=path.read_text(encoding='utf-8-sig')
        sections=[];fence='';blocks=0;tables=0
        for line in text.splitlines():
            mark=re.match(r'^\s*(`{3,}|~{3,})',line)
            if mark:
                if not fence:fence=mark[1][0];blocks+=1
                elif mark[1][0]==fence:fence=''
                continue
            if fence:continue
            if line.startswith('## '):sections.append(line[3:])
            if re.match(r'^\|\s*:?-+',line):tables+=1
        links=list(dict.fromkeys(re.findall(r'\]\((https?://[^\s)]+)\)',text)))
        if fence:errors.append(f'{path.name}: unclosed code fence')
        if len(text)<2500:errors.append(f'{path.name}: incomplete chapter text')
        if len(sections)<10:errors.append(f'{path.name}: incomplete learning outline')
        if not text.startswith(f'# 第{number:02}章'):errors.append(f'{path.name}: incorrect chapter heading')
        if not links:errors.append(f'{path.name}: missing source links')
        if not tables:errors.append(f'{path.name}: missing knowledge table')
        chapters.append(dict(chapter=f'ch{number:02}',characters=len(text),sections=sections,
                             codeExamples=blocks,tables=tables,references=links,
                             sourceDomains=sorted({urlparse(link).netloc for link in links})))
    report=dict(chapters=chapters,totalCharacters=sum(c['characters'] for c in chapters),
                errors=errors,note='Structure and rendering checks complement author/source review; these do not certify all technical claims or replace project-specific specifications.')
    output=ROOT/'reports'/'learning-docs-quality.json'
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(chapters=len(chapters),characters=report['totalCharacters'],errors=errors)))
    return int(bool(errors))

if __name__=='__main__':raise SystemExit(audit())
