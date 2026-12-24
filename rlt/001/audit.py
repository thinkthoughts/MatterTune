#!/usr/bin/env python3
"""RLT-MAT-001A: source AST seam, not installed ASE/Torch integration."""
import ast
import copy
import hashlib
import json
import pathlib
import platform
import sys
from types import SimpleNamespace
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = {
    "src/mattertune/wrappers/ase_calculator.py": "2f050546ab9749cc247bf22183ed1023f7b28c91",
    "src/mattertune/finetune/properties.py": "245d9b9ae0f90d079a6df93d46a82f5c2618193e",
}
def parse(path):
    raw = (ROOT / path).read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == SOURCE[path]
    return ast.parse(raw, filename=path)

def named(nodes, name):
    return next(n for n in nodes if getattr(n, "name", None) == name)

def execute(nodes, env):
    # Preserve AST bodies and decorators, postpone annotations only.
    prefix = ast.parse("from __future__ import annotations").body
    mod = ast.fix_missing_locations(ast.Module(body=prefix+nodes, type_ignores=[]))
    exec(compile(mod, "<pinned upstream AST>", "exec"), env)

def override(f): return f
class Atoms:
    def __init__(self, pos):
        self.pos = np.array(pos, dtype=float)
    def get_scaled_positions(self): return self.pos / 20
    def set_scaled_positions(self, p): self.pos = np.array(p)*20
class Calculator:
    # Not ASE! No cache policy; explicit calculate only.
    def __init__(self): self.results = {}; self.atoms = None
    def calculate(self, atoms): self.atoms = copy.deepcopy(atoms); self.results = {}

p = parse("src/mattertune/finetune/properties.py")
env = {"np":np, "override":override}
base = named(p.body, "PropertyConfigBase")
energy = named(p.body, "EnergyPropertyConfig")
forces = named(p.body, "ForcesPropertyConfig")
def prop_class(src, name):
    # Exact selected original methods with an intentionally minimal test base.
    functions = [named(base.body, "_numpy_dtype"),
                 named(src.body, "ase_calculator_property_name"),
                 named(src.body if name=="energy" else base.body, "prepare_value_for_ase_calculator")]
    scope = dict(env)
    execute(functions, scope)
    return type("FixtureProperty", (), {"name":name, "dtype":"float",
        "conservative":True, **{f.name:scope[f.name] for f in functions}})

w = parse("src/mattertune/wrappers/ase_calculator.py")
env = dict(env, Atoms=Atoms, Calculator=Calculator, copy=copy)
execute([named(w.body, "MatterTuneCalculator")], env)
Wrapper = env["MatterTuneCalculator"]
class Tensor:
    def __init__(self, x): self.x = np.asarray(x, dtype=np.float64)
    def detach(self): return self
    def cpu(self): return self
    def numpy(self): return self.x

def pair_model(r):
    e = 0.; f = np.zeros_like(r)
    for i in range(len(r)):
        for j in range(i+1,len(r)):
            d = r[i]-r[j]; e += float(d@d)/2; f[i] -= d; f[j] += d
    return e, f

class Model:
    def __init__(self, mutation=None):
        self.hparams = SimpleNamespace(properties=[prop_class(energy, "energy")(), prop_class(forces, "forces")()])
        self.mutation=mutation; self.device="cpu"; self.calls=0; self.double=False
    def to_device(self, device): self.device=device
    def model_to_double(self): self.double=True
    def set_disabled_heads(self, heads): self.disabled_heads=heads
    def batch_to_double(self, batch): return batch
    def atoms_to_data(self, atoms, has_labels): assert not has_labels; return atoms.pos
    def collate_fn(self, batch): return batch
    def batch_to_device(self, batch, device): return batch
    def predict_step(self, batch, batch_idx):
        self.calls += 1
        e,f = pair_model(batch[0])
        if self.mutation: e,f=self.mutation(e,f)
        return [{"energy":Tensor(e), "forces":Tensor(f)}]

R=np.array([[0.25,0.5,-0.25],[1.1,-0.4,0.8],[-0.3,1.25,0.1]],dtype=float)
TOL=2e-5
def oracle(r):
    center=r.mean(axis=0); d=r-center
    return len(r)*float((d*d).sum())/2,-len(r)*d
def evaluate(r, mutation=None, double=False, wrapper=None):
    calc = wrapper or Wrapper(Model(mutation),"cpu")
    if double: calc.set_use_double_precision()
    calc.calculate(Atoms(r),properties=["energy"])
    return calc, (calc.results["energy"],calc.results["forces"])
def check(r, result):
    e,f=result; ee,ff=oracle(r)
    return bool(np.isscalar(e) and np.shape(f)==r.shape and np.isfinite(e)
        and np.all(np.isfinite(f)) and abs(e-ee)<=TOL and np.allclose(f,ff,rtol=0,atol=TOL))
def raw(result):
    def finite(v):
        a=np.asarray(v)
        if a.ndim==0:
            return float(a) if np.isfinite(a) else str(float(a))
        return [finite(x) for x in a]
    return {"energy":finite(result[0]),"forces":finite(result[1])}
rows=[]
def record(id, ok, detail, required=True):
    rows.append(dict(id=id,status="PASS" if ok else "FAIL",required=required,detail=detail))
calc, base_result=evaluate(R)
record("A01",check(R,base_result),{"actual":raw(base_result),"oracle":raw(oracle(R))})
shift=R+np.array([2.,-3.,4.])
_,v=evaluate(shift)
record("A02",check(shift,v) and abs(v[0]-base_result[0])<=TOL and np.allclose(v[1],base_result[1],rtol=0,atol=TOL),raw(v))
Q=np.array([[0,-1,0],[1,0,0],[0,0,1]])
rot=R@Q.T
_,v=evaluate(rot)
record("A03",check(rot,v) and abs(v[0]-base_result[0])<=TOL and np.allclose(v[1],base_result[1]@Q.T,rtol=0,atol=TOL),raw(v))
ix=[2,0,1]; _,v=evaluate(R[ix])
record("A04",check(R[ix],v) and abs(v[0]-base_result[0])<=TOL and np.allclose(v[1],base_result[1][ix],rtol=0,atol=TOL),raw(v))
net=base_result[1].sum(axis=0)
record("A05",bool(np.max(np.abs(net))<=TOL),net.tolist())
errs={}
for h in [1e-2,1e-3,1e-4]:
    fd=np.zeros_like(R)
    for i,j in np.ndindex(R.shape):
        delta=np.zeros_like(R); delta[i,j]=h
        fd[i,j]=-(evaluate(R+delta)[1][0]-evaluate(R-delta)[1][0])/(2*h)
    errs[str(h)]=float(np.max(np.abs(fd-base_result[1])))
record("A06",sum(e<=2e-3 for e in errs.values())>=2,errs)
moved=R.copy(); moved[0,0]+=.13
_,v=evaluate(moved,wrapper=calc)
record("A07",calc.model.calls==2 and check(moved,v) and abs(v[0]-base_result[0])>TOL,{"calls":calc.model.calls,"output":raw(v)})
record("A08",calc.implemented_properties==["energy","forces"] and np.isscalar(v[0]) and v[1].shape==R.shape,
       {"keys":calc.implemented_properties,"force_shape":list(v[1].shape)})
dc,dv=evaluate(R,double=True)
record("A09",dc.model.double and dv[1].dtype==np.float32 and dv[0]==float(np.float32(oracle(R)[0])),
       {"model_double_flag":dc.model.double,"forces_dtype":str(dv[1].dtype),"energy":dv[0],"oracle_energy":oracle(R)[0]})
mutations={
"N01":lambda e,f:(e,-f),
"N02":lambda e,f:(e/len(R),f),
"N03":lambda e,f:(e,f[[2,0,1]]),
"N04":lambda e,f:base_result,
"N05":lambda e,f:(float("nan"),f),
"N06":lambda e,f:(e,f.ravel()),
"N07":lambda e,f:(e*1000,f*1000),
}
for id,mut in mutations.items():
    x=moved if id=="N04" else R
    _,out=evaluate(x,mutation=mut)
    record(id,not check(x,out),{"checker_rejected":not check(x,out),"wrapper_output":raw(out)})
for id in ("I01","I02"):
    rows.append(dict(id=id,status="BLOCKED",required=False,detail="Installed ASE/Torch/backbone and real checkpoint not exercised by this seam."))
report=dict(scope="SOURCE_COMPONENT_ONLY",python=platform.python_version(),numpy=np.__version__,source_blobs=SOURCE,
            harness_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),cases=rows)
report["summary"]={s:sum(r["status"]==s for r in rows) for s in ["PASS","FAIL","BLOCKED"]}
print(json.dumps(report,indent=2,allow_nan=False))
sys.exit(any(r["required"] and r["status"]!="PASS" for r in rows))
