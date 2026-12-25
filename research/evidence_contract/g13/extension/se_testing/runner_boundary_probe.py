"""SE-only feasibility probe. Two historical runner functions; mocked dependencies.
No private input, model execution, holdout, or scientific metric change.
Run from repo root: python -B research/evidence_contract/g13/extension/se_testing/runner_boundary_probe.py
"""
import hashlib, json, subprocess, types
from time import perf_counter
from statistics import mean
import numpy as np

PATH="research/evidence_contract/g13/confirmatory_run.py"
PINS=(("5a099dab82","a6c094e271237afa79c4e98709eb001c0abdb988",1507,"6181dd2d"),
      ("be7388750a","9798945d79be94ff81c49cfb9816643a39e0753e",2096,"4c9c5fc7"))
def fnv(s):
    h=2166136261
    for c in s: h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"
def source(pin):
    ref,blob,n,fp=pin
    raw=subprocess.check_output(["git","show",f"{ref}:{PATH}"])
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob
    s=raw.decode("utf-8")
    i=s.index("def capture_observation(")
    j=s.index("\ndef ",i+10)
    s=s[i:j].rstrip()+"\n"
    assert (len(s),fnv(s))==(n,fp)
    return s
ROLES=("id_number","dob","expiry_date")
ARMS=("old","new"); READER="old"; CONFIG={"kie":"combined_domain"}
class CVError(Exception): pass
cv2=types.SimpleNamespace(error=CVError)
def run(src,case):
    calls=[]
    class Engine:
        def locate(self,img):
            if case=="geometry_exception": raise RuntimeError("injected")
            return None
        def ocr(self,view,reader):
            calls.append(reader)
            if reader=="old" and case=="reader_exception": raise RuntimeError("injected")
            if reader=="old" and case=="input_mutation": view[0,0,0]=1
            t={"text":"TEST","confidence":.9}
            if reader=="old":
                if case=="parser_exception": t["text"]="FAIL"
                elif case=="missing_confidence": del t["confidence"]
                elif case=="nan_confidence": t["confidence"]=float("nan")
                elif case=="out_of_range_confidence": t["confidence"]=2.
                elif case=="string_confidence": t["confidence"]="0.9"
                elif case=="empty_tokens": return {"predictions":[]}
            return {"predictions":[t]}
    class Quality:
        def run(self,img):
            if case=="quality_exception": raise RuntimeError("injected")
            if case=="quality_missing_key": return {}
            if case=="quality_string_false": return {"passed":"false"}
            return {"passed":case!="quality_false"}
    def extract_fields(tokens,mode):
        if any(t["text"]=="FAIL" for t in tokens): raise ValueError("injected")
        return ({k:"TEST" for k in ROLES},{k:"value" for k in ROLES}) if tokens else ({},{})
    def mapped_field(k,v,state):
        return {"status":state,**({"value":v} if v is not None else {})}
    def operational_gates(fields,quality):
        return {"combined":bool(quality and fields["id_number"]["status"]=="value")}
    def make_view(img,loc,mode): return img.copy(),np.eye(3),"fixture",None
    env={**globals(),**locals()}; exec(src,env)
    try:
        result=env["capture_observation"](Engine(),Quality(),np.zeros((3,3,3),dtype=np.uint8))
        try: json.dumps(result,allow_nan=False)
        except (ValueError,TypeError) as e: return {"outcome":"serialization_error:"+type(e).__name__,"calls":len(calls)}
        return {"outcome":"returned","calls":len(calls),
                "failure":[r["failure"] for r in result["readers"].values()],
                "confidence":[r["confidence"] for r in result["readers"].values()],
                "combined":[r["gates"]["combined"] for r in result["readers"].values()]}
    except Exception as e: return {"outcome":"raised:"+type(e).__name__,"calls":len(calls)}
CASES=("clean","quality_false","quality_exception","geometry_exception","reader_exception","parser_exception","input_mutation","quality_missing_key","quality_string_false","missing_confidence","nan_confidence","out_of_range_confidence","string_confidence","empty_tokens")
if __name__=="__main__":
    old,new=map(source,PINS)
    report={c:{"before":run(old,c),"after":run(new,c)} for c in CASES}
    print(json.dumps(report,indent=2,allow_nan=False))
