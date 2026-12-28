"""Verify the bundled full simulation's provenance, record counts and risk identities."""
from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd
import decision_link_lab as lab
p=Path(__file__).resolve().parent
raw=(p/"link_project_original.py").read_bytes()
assert hashlib.sha1(f"blob {len(raw)}".encode()+b"\x00"+raw).hexdigest()=="dd085450009c196191c3b04a4dfc2f742fb02a4f"
r=p/"results"
c=json.loads((r/"config.json").read_text())
d=pd.read_csv(r/"per_seed.csv")
a=pd.read_csv(r/"audit_raw.csv")
b=pd.read_csv(r/"audit_bounds.csv")
seeds=c["exploration_seeds"]
assert set(d.seed)==set(seeds)
assert len(d)==44*len(seeds)
assert (d.n==c["records_per_seed"]).all()
assert (a.n==c["audit_records"]).all()
for z in [a,d]:
    assert (z.errors==z.fn+z.fp).all()
    assert (z.errors-z.reference_errors==z.harmful-z.corrected).all()
    assert (z.joint_both_correct+z.joint_both_wrong+z.old_link_harmful+z.old_link_corrected==z.n).all()
    assert np.allclose(z.error,z.errors/z.n)
    assert (z.unavailable+1e-14>=z.crc_loss).all()
    assert (z.unavailable+1e-14>=z.extra_erasure).all()
    assert (z.unavailable<=z.crc_loss+z.extra_erasure+1e-14).all()
nom=d[(d.scenario=="link")&(d.snr_db==12)&(d.extra_loss==0)]
assert nom.groupby("seed").positives.nunique().eq(1).all()
assert nom.groupby("mode").n.sum().eq(len(seeds)*c["records_per_seed"]).all()
assert np.allclose(nom.groupby("mode").over_air_ms.mean().loc[["raw","features","alarm"]],[5.184,.288,.144])
assert np.allclose(lab.audit_table(a)[["harm_ucb","fnr_ucb","excess_ucb"]],b[["harm_ucb","fnr_ucb","excess_ucb"]])
assert list(lab.audit_table(a).gate)==list(b.gate)
assert a.positives.nunique()==1
print("PASS: source blob, paired counts, record totals, nominal airtime, loss unions, and audit bounds.")
