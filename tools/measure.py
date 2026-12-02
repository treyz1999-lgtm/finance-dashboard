"""Fictional inputs; original functions extracted via AST, no personal rule reads."""
import ast
from decimal import Decimal
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import time
from types import SimpleNamespace
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'main.py').read_text(encoding='utf-8-sig')
tree=ast.parse(source)
checks=[]
def check(name,passed,**detail):checks.append(dict(name=name,passed=bool(passed),**detail))
errors=[]
state=SimpleNamespace(categories={'Uncategorized':[],'Food':['coffee'],'Housing':['rent'],'Travel':['bus']})
st=SimpleNamespace(session_state=state,write=lambda *a,**k:None,error=errors.append)
scope={'pd':pd,'st':st,'json':json}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name!='main'],type_ignores=[]),'main.py extracted functions','exec'),scope)
rules=json.loads(json.dumps(state.categories))
raw=[('rent','1,000.00','Debit','USD','Posted'),(' COFFEE ','5.25','Debit','USD','Posted'),('coffee','5.25','Debit','USD','Posted'),('bus','2.50','Debit','USD','Posted'),('coffee #123','7.00','Debit','USD','Posted'),('unknown','10.00','Debit','USD','Posted'),('coffee','-5.00','Debit','USD','Posted'),('salary','2,000.00','Credit','USD','Posted'),('gift','100.00','Credit','USD','Posted'),('bus','3.00','Debit','EUR','Pending'),('other','9.00','credit','USD','Posted')]
frame=pd.DataFrame([{'Date':'01 Dec 2026','Details':d,'Amount':a,'Debit/Credit':kind,'Currency':currency,'Status':status}for d,a,kind,currency,status in raw])
expected=['Housing','Food','Food','Travel','Uncategorized','Uncategorized','Food','Uncategorized','Uncategorized','Travel','Uncategorized']
report={'schemaVersion':1,'baseRevision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),'utc':pd.Timestamp.now(tz='UTC').isoformat(),'python':platform.python_version(),'os':platform.platform(),'sourceSha256':hashlib.sha256(source.encode()).hexdigest(),'dependencies':{p:importlib.metadata.version(p)for p in ('pandas','streamlit')},'layer':'original AST-extracted functions; stub UI/session; fictional rule/temp files; AppTest startup separately','checks':checks,'fixture':frame.to_dict('records'),'rules':rules}
with tempfile.TemporaryDirectory()as temp:
    scope['category_file']=str(Path(temp)/'categories.json')
    scope['save_categories']()
    check('rules save/reload',json.loads(Path(scope['category_file']).read_text())==rules)
    loaded=scope['load_transactions'](io.StringIO(frame.to_csv(index=False)))
    check('11 labeled row assignments',loaded is not None and loaded.Category.tolist()==expected,expected=expected,actual=None if loaded is None else loaded.Category.tolist())
    if loaded is not None:
        debit=loaded[loaded['Debit/Credit']=='Debit'];credit=loaded[loaded['Debit/Credit']=='Credit']
        expected_debit=sum(Decimal(a.replace(',',''))for _,a,k,_,_ in raw if k=='Debit')
        expected_credit=sum(Decimal(a.replace(',',''))for _,a,k,_,_ in raw if k=='Credit')
        check('debit total reconciles fixture inclusion',abs(float(debit.Amount.sum())-float(expected_debit))<1e-9,expected=str(expected_debit),actual=float(debit.Amount.sum()))
        check('credit total reconciles case-sensitive labels',abs(float(credit.Amount.sum())-float(expected_credit))<1e-9,expected=str(expected_credit),actual=float(credit.Amount.sum()))
        report['ruleCoverage']={'rows':11,'matched':int((loaded.Category!='Uncategorized').sum()),'unmatched':int((loaded.Category=='Uncategorized').sum()),'labeledMatchesCorrect':loaded.Category.tolist()==expected,'scope':'exact fictional fixture; not general classification accuracy'}
        report['summaryInclusion']={'debitRows':len(debit),'creditRows':len(credit),'unrecognizedLabelRows':len(loaded)-len(debit)-len(credit),'categoryDebitTotals':{k:float(v)for k,v in debit.groupby('Category').Amount.sum().items()},'limitation':'EUR Pending debit included without conversion/status filtering; lowercase credit excluded.'}
    tests=[('numeric-only amount column','Date,Details,Amount,Debit/Credit\n01 Dec 2026,coffee,5.25,Debit\n'),('null details','Date,Details,Amount,Debit/Credit\n01 Dec 2026,,"1,000",Debit\n'),('invalid date','Date,Details,Amount,Debit/Credit\nwrong,coffee,"1,000",Debit\n'),('missing amount','Date,Details\n01 Dec 2026,coffee\n'),('empty file','')]
    for name,csv in tests:
        errors.clear();actual=scope['load_transactions'](io.StringIO(csv))
        check('load error observed: '+name,actual is None and bool(errors),errors=list(errors),policy='Current whole-file load error; not row-level recovery.')
    state.categories['Other']=['coffee'];scope['save_categories']();state.categories=json.loads(Path(scope['category_file']).read_text())
    actual=scope['categorize_transactions'](pd.DataFrame({'Details':['coffee']})).Category.iloc[0]
    check('conflicting rule last category wins after reload',actual=='Other',actual=actual,ruleOrder=list(state.categories))
    state.categories=rules
    timing={}
    for rows in (100,1000):
        times=[]
        for i in range(11):
            data=pd.DataFrame({'Details':['coffee' if j%2==0 else 'new merchant'for j in range(rows)]})
            start=time.perf_counter_ns();out=scope['categorize_transactions'](data);elapsed=(time.perf_counter_ns()-start)/1e6
            assert int((out.Category=='Food').sum())==rows//2
            if i:times.append(elapsed)
        timing[str(rows)]={'rows':rows,'categoriesIncludingUncategorized':4,'activeRules':3,'samples':10,'warmups':1,'medianMs':statistics.median(times),'p95Ms':sorted(times)[9],'rawMs':times,'boundary':'categorization only; DataFrame construction, CSV parsing and UI excluded'}
    report['timings']=timing
    # Boot the unmodified script only in a temporary working directory with fixture rules.
    from streamlit.testing.v1 import AppTest
    before=os.getcwd();os.chdir(temp)
    try:
        Path('categories.json').write_text(json.dumps(rules))
        app=AppTest.from_file(str(ROOT/'main.py')).run(timeout=15)
        check('Streamlit initial screen without upload',not len(app.exception),exceptions=[e.message for e in app.exception])
        Path('categories.json').write_text('{bad json')
        app=AppTest.from_file(str(ROOT/'main.py')).run(timeout=15)
        report['corruptRuleFileObservation']={'exceptions':[e.message for e in app.exception],'handled':not bool(len(app.exception))}
    finally:os.chdir(before)
report['summary']={'checks':len(checks),'passed':sum(c['passed']for c in checks),'failed':sum(not c['passed']for c in checks)}
report['limitations']=['No browser upload/editor/rerun interaction verification; initial-screen AppTest only.','No personal categories.json read or modified. Rules/currency/status behavior is literal existing code, not ML or financial accuracy.','Corrupt JSON bootstrap failure, numeric-only CSV loader limitation and conflicting-rule precedence retained; no fixes.']
target=ROOT/'docs/evidence/baseline-01.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,indent=2,default=str),encoding='utf-8');print(report['summary'])
raise SystemExit(int(any(not c['passed']for c in checks)))
