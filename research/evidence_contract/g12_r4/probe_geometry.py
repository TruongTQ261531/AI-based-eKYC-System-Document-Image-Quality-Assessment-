"""Execute the pinned docTR geometry helper against numerical point fixtures only."""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

UPSTREAM = "51152b9b127134dbeaa0536b3fa1b8c43cace945412ba3df1f2753799c1a0ed1"
CACHE = Path("research/evidence_contract/local/g12_r4/doctr_predictor_base_1.1.0.py")


def native_helper():
    contents = CACHE.read_bytes()
    if hashlib.sha256(contents).hexdigest()!=UPSTREAM:
        raise ValueError("Unexpected upstream source")
    source = ast.parse(contents)
    functions = [node for node in ast.walk(source)
                 if isinstance(node,ast.FunctionDef) and node.name=="_remap_geometry"]
    isolated, = functions
    isolated.decorator_list = []
    namespace = {"Any":Any,"np":np}
    # Only the inspected coordinate helper is loaded. No package/model import.
    exec(compile(ast.Module(body=[isolated],type_ignores=[]),str(CACHE),"exec"),namespace)
    return namespace["_remap_geometry"]


def apply(points, matrix):
    return np.c_[points,np.ones(len(points))] @ matrix.T


def bounds(points):
    return np.array([points.min(axis=0),points.max(axis=0)])


def area(points):
    a,b = points.T
    return abs(float(a @ np.roll(b,-1) - b @ np.roll(a,-1)))/2


def same(a,b,description):
    if not np.allclose(a,b,atol=1e-12,rtol=1e-12):
        raise ValueError(description)


def main():
    helper = native_helper()
    sw,sh,ow,oh = 160,120,200,180
    view_scale = np.array([sw,sh])
    source_scale = np.array([ow,oh])
    view = np.array([[45,40],[81,40],[81,49],[45,49]],dtype=float)
    # Known affine maps, evaluated without clipping or quantization.
    rotate = np.array([[.8,-.6,45],[.6,.8,6]])
    translate = np.array([[1.,0.,7],[0.,1.,5]])
    def run(points, affine):
        obj=SimpleNamespace(geometry=(points/view_scale).tolist(), value="TOKEN",confidence=.75)
        helper(obj,affine,sw,sh,oh,ow)
        if (obj.value,obj.confidence)!=("TOKEN",.75):
            raise ValueError("Geometry helper touched recognition")
        return np.array(obj.geometry)*source_scale
    exact = apply(view,rotate)
    if np.any(exact<0) or np.any(exact>=source_scale-1):
        raise ValueError("Controlled case expects no clipping")
    quad = run(view,rotate)
    same(quad,exact,"polygon affine recovery")
    bbox = run(bounds(view),rotate)
    same(bbox,bounds(exact),"ordinary enclosing rectangle")
    translated = run(bounds(view),translate)
    same(translated,bounds(apply(view,translate)),"translation control")
    # Two alternative quads in the view have identical two-corner output.
    a=np.array([[45.,40.],[81.,43.],[81.,49.],[45.,46.]])
    b=np.array([[45.,43.],[81.,40.],[81.,46.],[45.,49.]])
    same(bounds(a),bounds(b),"identical enclosing rectangle precondition")
    ea,eb = apply(a,rotate),apply(b,rotate)
    if np.allclose(ea,eb):
        raise ValueError("Distinct source alternatives expected")
    same(run(bounds(a),rotate),run(bounds(b),rotate),"axis-aligned observations distinguish alternatives")
    anchor=np.array([47.,42.])
    def inside_convex(points, p):
        edge=np.roll(points,-1,axis=0)-points
        vector=p-points
        cross=edge[:,0]*vector[:,1]-edge[:,1]*vector[:,0]
        return bool(np.all(cross>0) or np.all(cross<0))
    point=apply(anchor[None,:],rotate)[0]
    flips=(inside_convex(ea,point),inside_convex(eb,point))
    if flips!=(True,False):
        raise ValueError("Anchor does not separate both compatible alternatives")
    ordinary_without_inverse=(view/view_scale)*source_scale
    print(json.dumps({"status":"PASS","upstream_sha256":UPSTREAM,
        "polygon_max_abs_error_px":float(np.max(np.abs(quad-exact))),
        "axis_aligned_rectangle_area_px2":round(float(np.prod(bbox[1]-bbox[0])),6),
        "true_polygon_area_px2":round(area(exact),6),
        "normalization_without_inverse_max_euclidean_error_px":round(float(np.linalg.norm(ordinary_without_inverse-exact,axis=1).max()),6),
        "translation_control":"PASS","identical_view_boxes_distinct_source_polygons":True,
        "same_source_anchor_membership_changes":list(flips),
        "numpy":np.__version__,"image_count":0,"model_calls":0},indent=2))


if __name__=="__main__":
    main()
