"""Geometry-runtime numerical checks; no image rendering or visual approval."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"studio/shared/procedural-assets"))
import numpy as np
from procassets.surface import generate
rows=[]
for kind in ["woven","oak_quiet","oak_quiet_tintable"]:
 a,n=generate(kind,19,512);b,_=generate(kind,19,512);c,_=generate(kind,20,512)
 assert np.array_equal(a,b) and not np.array_equal(a,c)
 assert np.isfinite(a).all() and np.isfinite(n).all()
 assert a.min()>=0 and a.max()<=1 and n.min()>=0 and n.max()<=1
 assert np.max(np.abs(np.linalg.norm(n*2-1,axis=-1)-1))<1e-5
 rows.append({"surface":kind,"size":512,"deterministic":True,"seedChangesPixels":True,"range":[float(a.min()),float(a.max())],"normalVectorsUnit":True,"pixelSha256":hashlib.sha256(a.tobytes()).hexdigest()})
print("SURFACE_CHECK",json.dumps(rows))
