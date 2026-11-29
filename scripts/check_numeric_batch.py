"""Recompute staged numerical examples using a restricted arithmetic AST.

No Python eval/exec or attribute/import access is used. Formula inputs are stored
separately from question options; formula-to-statement correspondence is reviewed.
"""
import argparse
import ast
import json
import math
import operator
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,
     ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow,
     ast.BitAnd:operator.and_,ast.BitOr:operator.or_,ast.BitXor:operator.xor,
     ast.LShift:operator.lshift,ast.RShift:operator.rshift}
UNARY={ast.UAdd:operator.pos,ast.USub:operator.neg,ast.Invert:operator.invert}
FUNCTIONS={'ceil':math.ceil,'floor':math.floor,'sqrt':math.sqrt,'log2':math.log2,
           'round':round,'min':min,'max':max,'sum':sum,'abs':abs}


def arithmetic(expression,inputs):
    tree=ast.parse(expression,mode='eval')
    if len(list(ast.walk(tree)))>200:raise ValueError('Expression is too large')
    def visit(node):
        if isinstance(node,ast.Expression):return visit(node.body)
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):return node.value
        if isinstance(node,ast.Name) and node.id in inputs:
            value=inputs[node.id]
            if type(value) not in (int,float,list,tuple):raise ValueError('Non-numeric input: '+node.id)
            return value
        if isinstance(node,(ast.List,ast.Tuple)):return [visit(item) for item in node.elts]
        if isinstance(node,ast.UnaryOp) and type(node.op) in UNARY:return UNARY[type(node.op)](visit(node.operand))
        if isinstance(node,ast.BinOp) and type(node.op) in BIN:
            left,right=visit(node.left),visit(node.right)
            if isinstance(node.op,(ast.Pow,ast.LShift,ast.RShift)) and abs(right)>64:raise ValueError('Exponent/shift out of range')
            return BIN[type(node.op)](left,right)
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in FUNCTIONS and not node.keywords:
            return FUNCTIONS[node.func.id](*(visit(arg) for arg in node.args))
        raise ValueError('Unsupported arithmetic node: '+type(node).__name__)
    result=visit(tree)
    if type(result) not in (int,float) or not math.isfinite(result):raise ValueError('Result must be a finite number')
    return result


def check_files(paths):
    results=[];seen=set()
    for path in paths:
        value=json.loads(Path(path).read_text(encoding='utf-8-sig'))
        checks=value['checks'] if isinstance(value,dict) else value
        for item in checks:
            identity=item['questionId']
            if identity in seen:raise ValueError('Duplicate numerical check: '+identity)
            seen.add(identity)
            try:
                result=arithmetic(item['expression'],item.get('inputs',{}))
                expected=item['expected'];tolerance=item.get('tolerance',1e-8)
                if type(expected) not in (int,float) or not math.isfinite(expected) or tolerance<0:raise ValueError('Invalid expected result/tolerance')
                passed=result==expected if type(result)==type(expected)==int else math.isclose(result,expected,rel_tol=0,abs_tol=tolerance)
                results.append({**item,'source':Path(path).name,'computed':result,'passed':passed})
            except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
                results.append({**item,'source':Path(path).name,'passed':False,'error':str(exc)})
    return {'total':len(results),'passed':sum(r['passed'] for r in results),'checks':results,
            'note':'Arithmetic is independent of answer-set grading; the stated assumptions and formula-to-question mapping require author/peer review.'}


if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'reports'/'r03-numerical-checks.json')
    args=parser.parse_args();report=check_files(args.files)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'total':report['total'],'passed':report['passed'],'failures':[r for r in report['checks'] if not r['passed']]},ensure_ascii=False,indent=2))
    raise SystemExit(report['total']!=report['passed'])
