"""Check conventional checkpoint validators on outputs of the pinned actual runner.
Only mocked upstream interfaces and symbolic image arrays. No model or private data.
"""
import itertools, json, hashlib, types
from time import perf_counter
from statistics import mean
import numpy as np
from checkpoint_probe import ROLES, ARMS, operational_gates, shape_valid, relations_valid, fnv
SOURCE='''def capture_observation(engine, quality_engine, img):
    started = perf_counter()
    quality_failure = geometry_failure = None
    try:
        quality = bool(quality_engine.run(img)["passed"])
    except (RuntimeError, ValueError, cv2.error) as exc:
        quality, quality_failure = False, type(exc).__name__
    try:
        view, inverse, mode, _ = make_view(img, engine.locate(img), "completion")
        geometry = {"view_sha256": hashlib.sha256(np.ascontiguousarray(view)).hexdigest(),
                    "shape": list(view.shape), "inverse_transform": inverse.tolist(), "mode": mode}
    except (RuntimeError, ValueError, cv2.error) as exc:
        view = None
        geometry_failure = "geometry/" + type(exc).__name__
        geometry = {"view_sha256": None, "shape": None, "inverse_transform": None, "mode": "failed"}
    records = {}
    for arm, reader in zip(ARMS, (READER, "v6"), strict=True):
        before = perf_counter()
        tokens, values, states, failure = [], {}, {}, geometry_failure
        if view is not None:
            try:
                tokens = engine.ocr(view, reader)["predictions"]
                values, states = extract_fields(tokens, mode=CONFIG["kie"])
            except Exception as exc:
                tokens, failure = [], "reader/" + type(exc).__name__
            if hashlib.sha256(np.ascontiguousarray(view)).hexdigest() != geometry["view_sha256"]:
                raise ValueError("Reader modified the shared rectified input")
        outputs = {k: mapped_field(k, values.get(k), states.get(k, "missing")) for k in ROLES}
        records[arm] = {"tokens": tokens, "predictions": outputs, "failure": failure,
                        "confidence": None if failure else (mean(t["confidence"] for t in tokens) if tokens else 0.0),
                        "gates": operational_gates(outputs, quality), "seconds": perf_counter() - before,
                        "view_sha256": geometry["view_sha256"]}
    return {"geometry": geometry, "quality_failure": quality_failure,
            "readers": records, "seconds": perf_counter() - started}
'''
assert (len(SOURCE),fnv(SOURCE))==(2096,'4c9c5fc7')
class CVError(Exception):pass
cv2=types.SimpleNamespace(error=CVError)
READER='old'; CONFIG={'kie':'combined_domain'}

def make_view(img,loc,mode):return img.copy(),np.eye(3),'fixture',None

def extract_fields(tokens,mode):
    if any(t['text']=='PARSER_FAIL' for t in tokens):raise ValueError('fixture')
    return ({'id_number':'TEST'},{'id_number':'value'}) if tokens else ({},{})

def mapped_field(k,value,state):
    if state!='value':return {'status':state}
    assert k=='id_number' and value=='TEST'
    return {'status':'value','value':value}
exec(SOURCE)

def evaluate():
    results=[]; signatures=set(); total_calls=0
    for q,g,a,b in itertools.product(('true','false','exception'),('ok','exception'),('normal','empty','reader_exception','parser_exception'),('normal','empty','reader_exception','parser_exception')):
        calls=[]
        class Q:
            def run(self,img):
                if q=='exception':raise RuntimeError('fixture')
                return {'passed':q=='true'}
        class E:
            def locate(self,img):
                if g=='exception':raise RuntimeError('fixture')
                return None
            def ocr(self,view,reader):
                calls.append(reader); m=a if reader=='old' else b
                if m=='reader_exception':raise RuntimeError('fixture')
                if m=='empty':return {'predictions':[]}
                return {'predictions':[{'text':'PARSER_FAIL' if m=='parser_exception' else 'TEST','confidence':.9,'box':[[0,0],[1,0],[1,1],[0,1]]}]}
        p=capture_observation(E(),Q(),np.zeros((3,3,3),dtype=np.uint8))
        json.dumps(p,allow_nan=False)
        assert shape_valid(p) and relations_valid(p),(q,g,a,b)
        for reader,mode in zip(ARMS,(a,b)):
            r=p['readers'][reader]; expected_accept=q=='true' and g=='ok' and mode=='normal'
            assert r['gates']['combined']==expected_accept,(q,g,a,b)
        assert len(calls)==(2 if g=='ok' else 0)
        total_calls+=len(calls)
        del p['seconds']
        for r in p['readers'].values():del r['seconds']
        signatures.add(json.dumps(p,sort_keys=True))
        results.append({'quality':q,'geometry':g,'old':a,'new':b,'valid':True})
    print(json.dumps({'scope':'actual runner source with test doubles; conditional software-flow validity only','source_function_fnv':'4c9c5fc7','cases':len(results),'distinct_output_signatures':len(signatures),'mock_reader_calls':total_calls,'false_alarms':0,'all_expected_gate_decisions':True,'real_ocr_calls':0},indent=2))
if __name__=='__main__':evaluate()
