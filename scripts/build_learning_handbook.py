"""Combine the independent chapter sources for convenient offline reading."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'docs'/'learning'

def build():
    chapters=[FOLDER/f'ch{number:02}.md' for number in range(6,15)]
    missing=[p.name for p in chapters if not p.is_file()]
    if missing:raise ValueError('Missing chapter documents: '+', '.join(missing))
    header='# 第06–14章 · 汽车电子通信、诊断与升级学习手册\n\n先理解知识和示例，再进入章节练习。具体接口以文中注明的版本与项目配置为准。\n\n'
    text=header+'\n\n---\n\n'.join(p.read_text(encoding='utf-8-sig').strip() for p in chapters)+'\n'
    output=FOLDER/'第06-14章学习手册.md'
    output.write_text(text,encoding='utf-8')
    print(f'Combined {len(chapters)} chapters; {len(text)} characters')
    return output

if __name__=='__main__':build()
