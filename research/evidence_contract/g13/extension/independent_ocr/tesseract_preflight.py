"""Independent OCR runtime preflight on authored non-credential text panels.
No external data, downloads, G13 images or model fitting. Numeric receipt only.
"""
import argparse, csv, hashlib, io, json, os, re, subprocess, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def line_tokens(im, executable='tesseract', language='eng+rus', psm=6, tessdata=None):
    b=io.BytesIO();im.save(b,format='PNG')
    t=time.perf_counter()
    proc=subprocess.run([executable,'stdin','stdout',*(['--tessdata-dir',str(tessdata)] if tessdata else []),'-l',language,'--psm',str(psm),'tsv'],input=b.getvalue(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
    lines={}
    for row in csv.DictReader(io.StringIO(proc.stdout.decode('utf-8')),delimiter='\t'):
        if row['level']!='5' or not row['text'].strip() or float(row['conf'])<0:continue
        key=tuple(row[k] for k in ('page_num','block_num','par_num','line_num'))
        lines.setdefault(key,[]).append(row)
    tokens=[]
    for rows in lines.values():
        x=min(int(r['left']) for r in rows);y=min(int(r['top']) for r in rows)
        x2=max(int(r['left'])+int(r['width']) for r in rows);y2=max(int(r['top'])+int(r['height']) for r in rows)
        tokens.append({'text':' '.join(r['text'] for r in rows),'box':[[x,y],[x2,y],[x2,y2],[x,y2]],'confidence':sum(float(r['conf']) for r in rows)/(100*len(rows))})
    return tokens,time.perf_counter()-t

def unrotate_box(box,w,h,angle):
    # Edge coordinates, not pixel-center coordinates. Map rotated OCR boxes to input frame.
    fn={0:lambda x,y:(x,y),90:lambda x,y:(w-y,x),270:lambda x,y:(y,h-x)}[angle]
    return [list(fn(x,y)) for x,y in box]

def self_test():
    for w,h in ((800,300),(300,800)):
        for angle in (0,90,270):
            rw,rh=(w,h) if angle==0 else (h,w)
            box=unrotate_box([[0,0],[rw,0],[rw,rh],[0,rh]],w,h,angle)
            assert set(map(tuple,box))=={(0,0),(w,0),(w,h),(0,h)}
    # Independent pixel-center check against PIL for an asymmetric rectangle.
    for w,h in ((80,30),(30,80)):
        im=Image.new('L',(w,h));ImageDraw.Draw(im).rectangle((3,5,11,17),fill=255)
        for angle in (0,90,270):
            x,y,x2,y2=im.rotate(angle,expand=True).getbbox()
            pts=unrotate_box([[x,y],[x2,y],[x2,y2],[x,y2]],w,h,angle)
            assert (min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts))==im.getbbox()
    return 12

def main():
    p=argparse.ArgumentParser();p.add_argument('--tesseract',default='tesseract');p.add_argument('--font',required=True,type=Path);p.add_argument('--tessdata',required=True,type=Path);a=p.parse_args()
    assert self_test()==12
    # Only generic synthetic text; no realistic ID document, personal data or official layout.
    # Both scripts, fixed two numeric strings, both orientation and blur conditions.
    configs=[]
    for script,head,lab,date_lab in [('latin','SYNTHETIC OCR TEST','SAMPLE CODE','TEST DATE'),('cyrillic','ТЕСТОВЫЙ ОБРАЗЕЦ','КОД ОБРАЗЦА','ДАТА ТЕСТА')]:
        for blur in (0,1.4):
            for angle in (0,90):
                im=Image.new('RGB',(900,300),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype(str(a.font),36)
                code='DEMO 0042 17';date='2099-07-15';d.text((30,24),head,font=font,fill='black');d.text((30,105),lab+': '+code,font=font,fill='black');d.text((30,186),date_lab+': '+date,font=font,fill='black')
                if blur:im=im.filter(ImageFilter.GaussianBlur(blur))
                im=im.rotate(angle,expand=True)
                row={'script':script,'blur_radius':blur,'input_rotation':angle,'views':[]}
                for v in (0,90,270):
                    toks,elapsed=line_tokens(im.rotate(v,expand=True),a.tesseract,tessdata=a.tessdata)
                    for t in toks:
                        b=unrotate_box(t['box'],*im.size,v)
                        assert all(0<=x<=im.width and 0<=y<=im.height for x,y in b)
                    def normalize(s):return re.sub(r'\s+','',s.upper())
                    text=normalize(' '.join(t['text'] for t in toks));row['views'].append({'rotation':v,'code_supported':normalize(code) in text,'date_supported':normalize(date) in text,'lines':len(toks),'mean_line_confidence':round(sum(t['confidence'] for t in toks)/len(toks),8) if toks else 0.0,'seconds':round(elapsed,4)})
                row['confidence_selected_rotation']=max(row['views'],key=lambda v:v['mean_line_confidence'])['rotation']
                chosen=next(v for v in row['views'] if v['rotation']==row['confidence_selected_rotation'])
                row['confidence_selected_both']=chosen['code_supported'] and chosen['date_supported']
                configs.append(row)
    out={'scope':'authored non-credential text panels only; not G13 performance','version':subprocess.check_output([a.tesseract,'--version'],text=True).splitlines()[0],'language':'eng+rus','psm':6,'font_sha256':sha(a.font),'language_sha256':{lang:sha(a.tessdata/(lang+'.traineddata')) for lang in ('eng','rus')},'geometry_tests':12,'panels':len(configs),'reader_calls':sum(len(x['views']) for x in configs),'upright_both':sum(x['views'][0]['code_supported'] and x['views'][0]['date_supported'] for x in configs),'any_view_both':sum(any(v['code_supported'] and v['date_supported'] for v in x['views']) for x in configs),'confidence_selected_both':sum(x['confidence_selected_both'] for x in configs),'details':configs}
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
