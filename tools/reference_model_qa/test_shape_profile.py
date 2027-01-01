from shape_profile import deform
import numpy as np
h=np.arange(0,2,.0005)
p=np.column_stack([np.full_like(h, .3), h, np.full_like(h,.62)])
a=dict(head_end=.25,collar=1.,head_drop=.15,width_ratio=1.1,depth_ratio=1.08,cheek_height=.2,cheek_sigma=.1,depth_pivot=.4)
q=deform(p,**a)
assert np.all(np.diff(q[:,1])>0)
assert np.array_equal(q[h>=1.],p[h>=1.])
assert np.isclose(q[h==.2,0],1.1*p[h==.2,0]).all()
assert np.isclose(q[0,1]-p[0,1],.15)
try:deform(p,**dict(a,head_drop=.75))
except ValueError:pass
else:raise AssertionError('fold-over accepted')
print('continuous proportion deformation: PASS')
