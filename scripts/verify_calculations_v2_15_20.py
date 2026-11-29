"""Independent checks for the second chapter 15–20 calculation batch.

All operands below are re-entered from the authored question statements. This
module imports no content builder and exports CHECKED_IDS for aggregate QA.
"""
from pathlib import Path
import json
import math

ROOT=Path(__file__).resolve().parents[1]
CHECKED_IDS={f'ch{chapter:02}-048' for chapter in range(15,21)}

def expected_value(question_id):
    if question_id=='ch15-048':
        frequency_hz,on_seconds=25_000,8e-6
        period_seconds=1/frequency_hz
        return on_seconds/period_seconds*100
    if question_id=='ch16-048':
        fit_value,per_hour_per_fit=25,1e-9
        return fit_value*per_hour_per_fit
    if question_id=='ch17-048':
        ms_per_image,image_count,budget_ms=.8,5,10
        return ms_per_image*image_count/budget_ms*100
    if question_id=='ch18-048':
        limit_ms,measured_ms,bounded_error_ms=4,3.95,.1
        return limit_ms-(measured_ms+bounded_error_ms)
    if question_id=='ch19-048':
        first_parallel_days,second_parallel_days,dependent_days=5,8,2
        return max(first_parallel_days,second_parallel_days)+dependent_days
    if question_id=='ch20-048':
        distinct_outcomes_executed,total_outcomes=5,8
        return distinct_outcomes_executed/total_outcomes*100
    raise AssertionError('Unregistered calculation '+question_id)

def main():
    seen=set()
    for chapter in range(15,21):
        path=ROOT/'data'/'chapters'/f'ch{chapter:02}.json'
        rows=json.loads(path.read_text(encoding='utf-8-sig'))
        additions=[q for q in rows if 26<=int(q['id'].split('-')[-1])<=50]
        assert len(additions)==25,(chapter,len(additions))
        for q in additions:
            if q['type']!='calculation':
                continue
            result=expected_value(q['id'])
            assert math.isclose(result,q['numericAnswer'],abs_tol=1e-12,rel_tol=1e-12),(q['id'],result,q['numericAnswer'])
            assert q['tolerance']>=0
            seen.add(q['id'])
            print(q['id'],'PASS',result)
    assert seen==CHECKED_IDS,(seen,CHECKED_IDS)
    print(f'PASS: {len(seen)} independent calculation checks')

if __name__=='__main__':
    main()
