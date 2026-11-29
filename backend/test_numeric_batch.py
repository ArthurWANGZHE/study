import pytest
from scripts.check_numeric_batch import arithmetic


def test_independent_arithmetic_vectors_and_non_executable_formulas():
    assert arithmetic('ceil((payload - ff) / cf)',{'payload':20,'ff':6,'cf':7})==2
    assert arithmetic('(status >> 3) & 1',{'status':0x2D})==1
    assert arithmetic('clock / (brp * (1 + tseg1 + tseg2))',{'clock':80000000,'brp':10,'tseg1':13,'tseg2':2})==500000
    assert arithmetic('sum([a,b]) - c',{'a':180,'b':60,'c':20})==220
    for expression in ['__import__("os")','x.__class__','open("secret")','2 ** 1000000']:
        with pytest.raises(ValueError):arithmetic(expression,{'x':1})
