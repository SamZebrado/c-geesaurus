"""Continuous parametric head/neck shape variant; coordinate convention: lateral, down, forward.
Apply while generating each surface (before writing mesh vertices). Pass all parameters in the same units
as points except scales. A fresh character still requires new observations and calibration.
"""
import numpy as np
def smoothstep(t):
    t=np.clip(t,0.0,1.0)
    return t*t*(3.0-2.0*t)
def deform(points, *, head_end, collar, head_drop, width_ratio, depth_ratio, cheek_height, cheek_sigma, depth_pivot):
    gap=collar-head_end
    if gap<=0 or not (0<=head_drop<gap/1.5) or min(width_ratio,depth_ratio,cheek_sigma)<=0:
        raise ValueError('invalid blend width, invalid proportions or non-monotone axial map')
    src=np.asarray(points,dtype=float);dst=src.copy();h=src[...,1]
    attachment=1.0-smoothstep((h-head_end)/gap)
    cheek=np.exp(-.5*((h-cheek_height)/cheek_sigma)**2)*attachment
    dst[...,0]=src[...,0]*(1.0+(width_ratio-1.0)*cheek)
    dst[...,1]=h+head_drop*attachment
    dst[...,2]=depth_pivot+(src[...,2]-depth_pivot)*(1.0+(depth_ratio-1.0)*cheek)
    # Exact unaffected coordinates below collar, including original floating-point representation.
    return np.where((h>=collar)[...,None],src,dst)
