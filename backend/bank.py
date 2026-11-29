"""Single editable question-bank normalization. No question data is embedded here."""
import json
import re
import os
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

ACTIVE_TYPES = {'single', 'multiple', 'boolean'}


def parse_bank(value):
    version = value.get('version', '1.1.0') if isinstance(value, dict) else '1.1.0'
    if not isinstance(version,str):raise ValueError('version 必须是字符串')
    rows = value.get('questions') if isinstance(value, dict) else value
    if not isinstance(rows, list):
        raise ValueError('questions 必须是数组')
    output, seen = [], set()
    for index, raw in enumerate(rows):
        if not isinstance(raw, dict):
            raise ValueError(f'第 {index+1} 题必须是对象')
        q = dict(raw)
        identity = q.get('id')
        if not isinstance(identity, str) or not identity or identity in seen:
            raise ValueError(f'无效或重复 id：{identity}')
        seen.add(identity)
        if not isinstance(q.get('type'),str) or q.get('type') not in ACTIVE_TYPES:
            raise ValueError(f'{identity}：只支持 single、multiple、boolean')
        if not re.fullmatch(r'ch(0[1-9]|1[0-9]|20)', str(q.get('chapterId', ''))):
            raise ValueError(f'{identity}：chapterId 必须是 ch01–ch20')
        if isinstance(q.get('difficulty'),bool) or q.get('difficulty') not in (1, 2, 3, 4, 5):
            raise ValueError(f'{identity}：difficulty 必须是 1–5')
        if not isinstance(q.get('question'), str) or not q['question'].strip() or not isinstance(q.get('explanation'), str) or not q['explanation'].strip():
            raise ValueError(f'{identity}：题干和解析不能为空')
        options = q.get('options', {'A': '正确', 'B': '错误'} if q['type'] == 'boolean' else None)
        if isinstance(options, dict):
            options = [{'id': key, 'text': text} for key, text in options.items()]
        if not isinstance(options, list) or not 2 <= len(options) <= 8:
            raise ValueError(f'{identity}：需要 2–8 个选项')
        if any(not isinstance(o, dict) or not isinstance(o.get('id'), str) or not isinstance(o.get('text'), str) or not o['text'].strip() for o in options):
            raise ValueError(f'{identity}：选项格式有误')
        option_ids = [o['id'] for o in options]
        answers = q.get('answers', q.get('correctAnswers'))
        if len(set(option_ids)) != len(option_ids) or not isinstance(answers, list) or not answers or any(a not in option_ids for a in answers) or len(set(answers)) != len(answers):
            raise ValueError(f'{identity}：正确答案必须是唯一有效选项 id 数组')
        if (q['type'] == 'multiple' and len(answers) < 2) or (q['type'] != 'multiple' and len(answers) != 1):
            raise ValueError(f'{identity}：单选/判断需 1 个答案，多选至少 2 个')
        if q['type'] == 'boolean' and len(options) != 2:
            raise ValueError(f'{identity}：判断题必须是两个选项')
        reasons = q.get('optionExplanations')
        if not isinstance(reasons, dict) or any(not isinstance(reasons.get(key), str) or not reasons[key].strip() for key in option_ids):
            raise ValueError(f'{identity}：每个选项需要 optionExplanations')
        if not isinstance(q.get('references',[]),list):raise ValueError(f'{identity}：references 必须是数组')
        references = [{'title': r, 'url': r} if isinstance(r, str) else r for r in q.get('references', [])]
        for reference in references:
            if not isinstance(reference, dict) or not isinstance(reference.get('title'), str) or not isinstance(reference.get('url'),str):
                raise ValueError(f'{identity}：参考资料格式错误')
            parsed_url=urlparse(reference.get('url', ''))
            if parsed_url.scheme not in ('http','https') or not parsed_url.netloc:
                raise ValueError(f'{identity}：参考资料需要有效HTTP/HTTPS网址')
        status = q.get('verificationStatus', 'needs_review')
        if status == 'unverified':
            status = 'needs_review'
        if status not in ('verified', 'needs_review') or status == 'verified' and not references:
            raise ValueError(f'{identity}：已审核题需要参考来源；草稿用 needs_review')
        q.update(title=q.get('title', q['question'][:40]), options=options, correctAnswers=answers,
                 subchapterId=q.get('subchapterId', q['chapterId']+'-s1'),
                 knowledgePointIds=q.get('knowledgePoints', q.get('knowledgePointIds', [q.get('title', q['question'][:40])])),
                 engineeringContext=q.get('engineeringContext', q['explanation']), commonMistakes=q.get('commonMistakes', []),
                 terminology=q.get('terminology', []), references=references, relatedQuestionIds=q.get('relatedQuestionIds', []),
                 tags=q.get('tags', []), estimatedTime=q.get('estimatedTime', 60), version=q.get('version', version), verificationStatus=status)
        if not isinstance(q['title'],str) or not q['title'].strip() or not isinstance(q['subchapterId'],str) or not q['subchapterId'].startswith(q['chapterId']+'-'):
            raise ValueError(f'{identity}：标题或二级分类不正确')
        for field in ('knowledgePointIds','commonMistakes','relatedQuestionIds','tags'):
            if not isinstance(q[field],list) or any(not isinstance(item,str) for item in q[field]):
                raise ValueError(f'{identity}：{field} 必须是字符串数组')
        if not q['knowledgePointIds'] or not isinstance(q['engineeringContext'],str) or not q['engineeringContext'].strip():
            raise ValueError(f'{identity}：知识点和工程说明不能为空')
        if not isinstance(q['estimatedTime'],(int,float)) or isinstance(q['estimatedTime'],bool) or q['estimatedTime']<=0:
            raise ValueError(f'{identity}：estimatedTime 必须为正数')
        if not isinstance(q['version'],str) or not isinstance(q['terminology'],list) or any(not isinstance(t,dict) or any(not isinstance(t.get(k),str) for k in ('term','fullName','definition')) for t in q['terminology']):
            raise ValueError(f'{identity}：版本或术语格式有误')
        output.append(q)
    for q in output:
        q['relatedQuestionIds'] = [key for key in q['relatedQuestionIds'] if key in seen]
    return {'version': version, 'questions': output}


def read_bank(path: Path):
    return parse_bank(json.loads(Path(path).read_text(encoding='utf-8-sig')))


def replace_bank(path: Path, value):
    """Validate first, keep one recovery copy, then replace the sole source file."""
    parsed = parse_bank(value)
    path=Path(path)
    descriptor, temporary=tempfile.mkstemp(prefix='question-bank-',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(descriptor,'w',encoding='utf-8') as stream:
            json.dump(value,stream,ensure_ascii=False,indent=2,allow_nan=False)
            stream.write('\n')
        if path.exists():
            path.with_name('question_bank.previous.json').write_bytes(path.read_bytes())
        for attempt in range(6):
            try:
                os.replace(temporary,path);break
            except PermissionError:
                if attempt==5:raise
                time.sleep(.025*2**attempt)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)
    return parsed
