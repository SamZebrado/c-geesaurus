"""Compare two independently rendered, identically framed RGBA view sets; never warp.
Pillow 10+ and NumPy required. Example: python compare_views.py A B front side.
A/color_front.png and B/color_front.png must contain transparent background.
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import numpy as np
from PIL import Image
def score(a,b):
    if a.shape!=b.shape or a.ndim!=3 or a.shape[-1]!=4:
        raise ValueError('two equally sized RGBA views required')
    left,right=a[...,3]>127,b[...,3]>127; both=left & right; either=left | right
    if not left.any() or not right.any() or left.all() or right.all():
        raise ValueError('empty or opaque mask; export RGBA with transparent background')
    rgb=np.abs(a[...,:3].astype(np.float64)-b[...,:3])
    return {'silhouette_IoU':float(both.sum()/either.sum()),'mean_abs_RGB_on_overlap_8bit':float(rgb[both].mean()) if both.any() else None,'overlap_px':int(both.sum()),'union_px':int(either.sum()),'exact_RGBA_px_fraction':float((a==b).all(-1).mean())}
if __name__=='__main__':
    cli=ArgumentParser(description=__doc__);cli.add_argument('reference',type=Path);cli.add_argument('render',type=Path);cli.add_argument('views',nargs='+');args=cli.parse_args();out={}
    for v in args.views:
        def load(p):
            with Image.open(p/('color_'+v+'.png')) as im:
                if im.mode!='RGBA':raise ValueError('RGBA required: '+str(im.mode))
                return np.array(im)
        out[v]=score(load(args.reference),load(args.render))
    print(json.dumps(out,indent=2))
