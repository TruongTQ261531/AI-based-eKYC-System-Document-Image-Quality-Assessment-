"""Bounded SE diagnostic: source-extracted checkpoint/gate, synthetic non-ID fixtures.
No inference or private files. Source fingerprints verified against pinned GitHub text.
"""
import copy, hashlib, json, math, re, tempfile, unicodedata
from datetime import datetime
from pathlib import Path
from statistics import mean

# Exact function slices from d5f3916; their source fingerprints are checked below.
SOURCE = '''def checkpoint(path, expected):
    raw = json.loads(path.read_bytes())
    payload = raw["observation"]
    if (raw["provenance"] != expected or raw["payload_sha256"] != hashlib.sha256(encode(payload)).hexdigest()
            or set(payload["readers"]) != set(ARMS)
            or any(r["view_sha256"] != payload["geometry"]["view_sha256"] for r in payload["readers"].values())):
        raise ValueError(f"Checkpoint provenance or payload mismatch: {path.name}")
    return payload

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\\n").encode()

def operational_gates(fields, quality):
    # Date absence remains an explicit prediction status and can count as a scored error.
    required = {"id_number": {"kind": "identifier"}}
    required.update({r: {"kind": "date"} for r in ROLES[1:]
                     if fields[r]["status"] not in ("missing", "abstained")})
    accepted = schema(fields, required)
    return dict(quality=bool(quality), schema=accepted, combined=accepted and bool(quality))

def schema(predictions, fields):
    for key, spec in fields.items():
        pred = predictions[key]
        if pred["status"] != "value" or normalize(pred["value"], spec) is None:
            return False
        if key == "id_number" and not re.fullmatch(r"[A-Za-z0-9-]+", pred["value"]):
            return False
    return True

def normalize(value, spec):
    """Only canonical Unicode and outer ASCII whitespace normalization."""
    if spec["kind"] not in ("text", "identifier", "date"):
        raise ValueError("Unsupported field kind")
    if not isinstance(value, str):
        return None
    value = unicodedata.normalize("NFC", value.strip(" \\t\\r\\n"))
    if spec["kind"] == "date":
        pattern, fmt = DATE_FORMATS[spec.get("format", "ISO")]
        if not re.fullmatch(pattern, value):
            return None
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            return None
    return value or None
'''
PINS={"checkpoint":(484,"9511d199"),"encode":(109,"5715d098"),"operational_gates":(454,"88bab0cb"),"schema":(333,"c60802fc"),"normalize":(653,"e107f841")}

def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"
for name,pin in PINS.items():
    start=SOURCE.index('def '+name+'('); end=SOURCE.find('\ndef ',start+4)
    part=SOURCE[start:end if end>=0 else None].rstrip()+'\n'
    assert (len(part),fnv(part))==pin,(name,len(part),fnv(part))
ROLES=('id_number','dob','expiry_date'); ARMS=('old','new')
DATE_FORMATS={'ISO':(r'\d{4}-\d{2}-\d{2}','%Y-%m-%d')}
exec(SOURCE)
EXPECTED={'lock_sha256':'synthetic-lock','capture_index':0,'image_sha256':'synthetic-image'}

def fixture():
    pred={r:{'status':'missing'} for r in ROLES};pred['id_number']={'status':'value','value':'TEST'}
    tok={'text':'TEST','box':[[0,0],[1,0],[1,1],[0,1]],'confidence':.9}
    return {'geometry':{'view_sha256':'fixture','mode':'fixture','shape':[3,3,3],'inverse_transform':[[1,0,0],[0,1,0],[0,0,1]]},'quality_failure':None,'seconds':1.,'readers':{a:{'tokens':[copy.deepcopy(tok)],'predictions':copy.deepcopy(pred),'failure':None,'confidence':.9,'gates':operational_gates(pred,True),'seconds':.2,'view_sha256':'fixture'} for a in ARMS}}

def num(x):return type(x) in (int,float) and math.isfinite(x)
def conf(x):return num(x) and 0<=x<=1

def shape_valid(p):
    # Ordinary local schema/type/range checks. Not a proposed new method.
    try:
        if not num(p['seconds']) or p['seconds']<0:return False
        if p['quality_failure'] is not None and not isinstance(p['quality_failure'],str):return False
        g=p['geometry']; v=g['view_sha256'];
        if v is not None and not isinstance(v,str):return False
        if not isinstance(g['mode'],str):return False
        if g['shape'] is not None and (len(g['shape'])!=3 or any(type(x)!=int or x<=0 for x in g['shape'])):return False
        if g['inverse_transform'] is not None and (len(g['inverse_transform'])!=3 or any(len(row)!=3 or not all(map(num,row)) for row in g['inverse_transform'])):return False
        for r in p['readers'].values():
            if r['failure'] is not None and not isinstance(r['failure'],str):return False
            if r['confidence'] is not None and not conf(r['confidence']):return False
            if not num(r['seconds']) or r['seconds']<0:return False
            if type(r['tokens'])!=list:return False
            for t in r['tokens']:
                if not isinstance(t['text'],str) or not conf(t['confidence']):return False
                if len(t['box'])!=4 or any(len(x)!=2 or not all(map(num,x)) for x in t['box']):return False
            if set(r['predictions'])!=set(ROLES):return False
            for f in r['predictions'].values():
                if f['status']=='value':
                    if not isinstance(f.get('value'),str) or not f['value'].strip():return False
                elif f['status'] not in ('missing','abstained','malformed') or f.get('value') is not None:return False
            if set(r['gates'])!={'quality','schema','combined'} or any(type(x)!=bool for x in r['gates'].values()):return False
        return True
    except (KeyError,TypeError,ValueError,AttributeError):return False

def relations_valid(p):
    # Ordinary relational assertions across stage outputs. Derived from the pinned runner.
    try:
        g=p['geometry']; rr=list(p['readers'].values()); q=rr[0]['gates']['quality']
        if any(r['gates']['quality']!=q for r in rr):return False
        if p['quality_failure'] is not None and q:return False
        if g['view_sha256'] is None:
            if g['shape'] is not None or g['inverse_transform'] is not None or g['mode']!='failed':return False
            if any(not r['failure'] or not r['failure'].startswith('geometry/') for r in rr):return False
        else:
            if g['shape'] is None or g['inverse_transform'] is None or g['mode']=='failed':return False
            if any(r['failure'] and r['failure'].startswith('geometry/') for r in rr):return False
        for r in rr:
            if r['failure']:
                if r['tokens'] or r['confidence'] is not None or any(f['status']!='missing' for f in r['predictions'].values()):return False
            else:
                expected=mean(t['confidence'] for t in r['tokens']) if r['tokens'] else 0.
                if r['confidence'] is None or not math.isclose(r['confidence'],expected,rel_tol=0,abs_tol=1e-12):return False
            if r['gates']!=operational_gates(r['predictions'],q):return False
        return True
    except (KeyError,TypeError,ValueError,AttributeError):return False

def setp(p,path,value):
    for key in path[:-1]:p=p[key]
    p[path[-1]]=value

def change(path,val):return lambda p:setp(p,path,val)
def control_quality(p):
    p['quality_failure']='RuntimeError'
    for r in p['readers'].values():r['gates']=operational_gates(r['predictions'],False)
def control_reader(p):
    r=p['readers']['old'];r.update(tokens=[],failure='reader/RuntimeError',confidence=None,predictions={k:{'status':'missing'} for k in ROLES});r['gates']=operational_gates(r['predictions'],True)
def control_geometry(p):
    p['geometry'].update(view_sha256=None,shape=None,inverse_transform=None,mode='failed')
    for r in p['readers'].values():r.update(tokens=[],failure='geometry/RuntimeError',confidence=None,predictions={k:{'status':'missing'} for k in ROLES},view_sha256=None);r['gates']=operational_gates(r['predictions'],True)
def control_empty(p):
    r=p['readers']['old'];r.update(tokens=[],confidence=0.,predictions={k:{'status':'missing'} for k in ROLES});r['gates']=operational_gates(r['predictions'],True)
CASES=[('normal','control',lambda p:None),('quality_exception_handled','control',control_quality),('reader_exception_handled','control',control_reader),('geometry_exception_handled','control',control_geometry),('empty_recognition','control',control_empty),
('wrong_provenance','envelope',lambda p:None),('stale_payload_hash','envelope',lambda p:None),('view_hash_disagreement','envelope',change(['readers','old','view_sha256'],'different')),
('quality_string','local',change(['readers','old','gates','quality'],'false')),('confidence_range','local',change(['readers','old','confidence'],2.0)),('token_confidence_type','local',change(['readers','old','tokens',0,'confidence'],'0.9')),('negative_elapsed','local',change(['readers','old','seconds'],-1)),('bad_prediction_status','local',change(['readers','old','predictions','dob','status'],'bogus')),('nonvalue_with_value','local',change(['readers','old','predictions','dob','value'],'TEST')),('missing_gate','local',lambda p:p['readers']['old']['gates'].pop('combined')),
('confidence_mean_disagreement','relation',change(['readers','old','confidence'],.8)),('combined_disagreement','relation',change(['readers','old','gates','combined'],False)),('schema_disagreement','relation',change(['readers','old','gates','schema'],False)),('quality_shared_disagreement','relation',change(['readers','old','gates','quality'],False)),('quality_exception_but_pass','relation',change(['quality_failure'],'RuntimeError')),('failure_but_values','relation',change(['readers','old','failure'],'reader/RuntimeError')),('success_but_no_confidence','relation',change(['readers','old','confidence'],None)),('geometry_success_missing_shape','relation',change(['geometry','shape'],None)),('geometry_failure_but_success','relation',change(['geometry','mode'],'failed'))]

def main():
    results=[]
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'fixture.json'
        for name,family,mutate in CASES:
            p=fixture();mutate(p)
            env={'observation':p,'provenance':copy.deepcopy(EXPECTED),'payload_sha256':hashlib.sha256(encode(p)).hexdigest()}
            if name=='wrong_provenance':env['provenance']['capture_index']=1
            if name=='stale_payload_hash':env['payload_sha256']='stale'
            path.write_bytes(encode(env))
            try:out=checkpoint(path,EXPECTED);base=True
            except (ValueError,KeyError,TypeError):out=None;base=False
            local=base and shape_valid(out); relational=local and relations_valid(out)
            results.append({'fixture':name,'family':family,'legacy_accept':base,'local_accept':local,'relational_accept':relational})
    metrics={}
    for key in ['legacy_accept','local_accept','relational_accept']:
        metrics[key]={'detected':sum(not r[key] for r in results if r['family']!='control'),'false_alarms':sum(not r[key] for r in results if r['family']=='control')}
    assert all(x['false_alarms']==0 for x in metrics.values())
    assert [v['detected'] for v in metrics.values()]==[3,10,19],metrics
    print(json.dumps({'scope':'constructed checkpoint payloads, not real historical failures or security test','source_fingerprints':PINS,'fixtures':len(results),'faults':19,'controls':5,'metrics':metrics,'results':results},indent=2))
if __name__=='__main__':main()
