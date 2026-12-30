"""Produce two panels per test unit without loading OCR or archived transcriptions."""
from pathlib import Path
import argparse,json,sys,random,shutil
import numpy as np
import cv2
from compute_iaa import IDS,CAL_IDS
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'reviewer_artifact_v12/image_check'))
from replay import fetch,warp,WINDOWS


def build(cache,folder,calibration=False):
    assert not any((p/'.git').exists() for p in [folder,*folder.parents])
    fetch(cache,False)
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    ids=CAL_IDS if calibration else IDS
    order=list(range(12)) if calibration else list(range(12,48))
    random.SystemRandom().shuffle(order)
    (folder/'private_order.json').write_text(json.dumps(order))
    for k in 'AB':
        src=HERE/'calibration_12'/f'annotator_{k}_cal.csv' if calibration else HERE/f'annotator_{k}.csv'
        shutil.copy(src,folder)
    height=6 if calibration else 9
    for page in range(len(ids)//height):
        grid=np.full((height*120,1130,3),255,np.uint8)
        for row in range(height):
            j=height*page+row
            i,c=divmod(order[j],3)
            kind=list(WINDOWS)[c]
            a,b,x,y=WINDOWS[kind]
            top=row*120
            cv2.putText(grid,ids[j],(8,top+61),0,.8,(0,0,0),2)
            for col,mode in enumerate(['photo','scan_upright']):
                im=warp(cache,mode,kind,i+1)
                crop=im[b-4:y+4,a-6:x+6]
                scale=min(510/crop.shape[1],106/crop.shape[0])
                patch=cv2.resize(crop,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
                left=80+col*524
                grid[top+5:top+5+patch.shape[0],left:left+patch.shape[1]]=patch
        assert cv2.imwrite(str(folder/f'blind_{page+1}.png'),grid)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    cli=argparse.ArgumentParser()
    cli.add_argument('cache',type=Path)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--calibration',action='store_true')
    args=cli.parse_args()
    build(args.cache.resolve(),args.folder.resolve(),args.calibration)
