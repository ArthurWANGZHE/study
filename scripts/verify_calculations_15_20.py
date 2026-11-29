"""Independent numerical audit of authored calculation questions, chapters 15–20.

Uses problem inputs and standard arithmetic rather than importing the content builder
or reusing its numericAnswer values. Fails on unrecognised calculation additions.
"""
from pathlib import Path
import json
import math

ROOT=Path(__file__).resolve().parents[1]

def independently_calculate(title):
    if title=='Fan RPM':
        pulse_count,pulses_per_revolution,sample_seconds=80,2,1
        return pulse_count/pulses_per_revolution/sample_seconds*60
    if title=='Thermal Resistance':
        ambient_c,power_w,thermal_resistance_c_per_w=40,12,3
        return ambient_c+power_w*thermal_resistance_c_per_w
    if title=='FTTI Budget':
        ftti_ms,detection_ms,decision_ms,reaction_ms=120,35,15,40
        return ftti_ms-sum((detection_ms,decision_ms,reaction_ms))
    if title=='Diagnostic Coverage Teaching Model':
        detected_fit,total_fit=92,100
        return detected_fit/total_fit*100
    if title=='MAC Guess Probability':
        tag_bits=16
        return 1<<tag_bits
    if title=='Timing Allocation':
        total_ms,power_ms,boot_ms,os_ms,margin_ms=600,80,140,220,40
        return total_ms-sum((power_ms,boot_ms,os_ms,margin_ms))
    if title=='Requirement Coverage':
        verified,applicable=60,80
        return verified/applicable*100
    if title=='Review Completion':
        accepted,planned=32,40
        return accepted/planned*100
    if title=='Variant Build Count':
        hardware,customer,mode=2,3,2
        return math.prod((hardware,customer,mode))
    if title=='Test Pass Rate':
        passed,planned=80,100
        return passed/planned*100
    if title=='Trace Timestamp Offset':
        log_sync,reference_sync,log_event=10.000,12.500,11.200
        return log_event+(reference_sync-log_sync)
    raise AssertionError('No independent calculation registered for '+title)

BASE_IDS = {f'ch{c:02}-{i:03}' for c in range(15, 21) for i in range(1, 26)}
CHECKED_IDS = {'ch20-016', 'ch18-014', 'ch19-017', 'ch16-015', 'ch18-015', 'ch20-015', 'ch19-016', 'ch15-014', 'ch15-015', 'ch17-015', 'ch16-016'}

def main():
    count=0
    for chapter in range(15,21):
        rows=json.loads((ROOT/'data'/'chapters'/f'ch{chapter:02}.json').read_text(encoding='utf-8-sig'))
        for q in rows:
            if q['id'] not in BASE_IDS or q['type']!='calculation':
                continue
            expected=independently_calculate(q['title'])
            assert math.isclose(expected,q['numericAnswer'],rel_tol=0,abs_tol=1e-9),(q['id'],expected,q['numericAnswer'])
            assert q['tolerance']>=0,q['id']
            print(q['id'],q['title'],'PASS',expected)
            count+=1
    assert count==11,count
    # Cross-check the worked DTC example independently as bit arithmetic.
    assert [bit for bit in range(8) if 0x2d & (1<<bit)]==[0,2,3,5]
    # Teaching counter sequence 0…3: F,F,P,F,F.
    counter=0
    for step in (1,1,-1,1,1):
        counter=max(0,min(3,counter+step))
    assert counter==3
    print(f'PASS: {count} calculations + DTC bit decomposition + debounce sequence')

if __name__=='__main__':
    main()
