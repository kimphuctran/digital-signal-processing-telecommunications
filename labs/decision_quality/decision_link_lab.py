"""DSP telemetry: paired decision-quality lab, synthetic data only.
Run: python decision_link_lab.py [--seeds 8 --records 768 --audit-records 4096]
Requires numpy, scipy, matplotlib, pandas; original module is an unchanged snapshot.
"""
from pathlib import Path
import argparse
import json
import platform
import numpy as np
import pandas as pd
import scipy
from scipy.stats import beta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import link_project_original as base

MODES = ("raw", "features", "alarm")
DEFAULT_BITS = {"raw": 12, "features": 16, "alarm": 1}
H = np.array([1., 0, 0, .35])/np.sqrt(1+.35**2)
OLD = .15
SNR_GRID = [0, 4, 8, 12, 16, 20, np.inf]
LOSS_GRID = [0., .01, .05, .10]
Q_GRID = {"raw": [4, 8, 12], "features": [4, 8, 16], "alarm": [1]}
# Teaching assumptions: dimensionless cost units per record; air time in milliseconds.
COST_FN, COST_FP, COST_AIR, COST_FALLBACK = 10., 1., .05, .25
AUDIT_SNR, AUDIT_LOSS = 12., .02
HARM_LIMIT, FN_LIMIT, EXCESS_LIMIT = .05, .25, 0.
ALPHA = .05
AUDIT_SEED = 88001

def pack_words(q, bits):
    q = np.asarray(q, dtype=np.int64)
    bb = ((q[..., None] >> np.arange(bits-1, -1, -1)) & 1)
    return np.packbits(bb.reshape(q.shape[0], -1).astype(np.uint8), axis=1)

def unpack_words(payload, bits, words, signed=False):
    bb = np.unpackbits(payload, axis=1)[:, :bits*words]
    q = bb.reshape(-1, words, bits).astype(np.int64) @ (1 << np.arange(bits-1,-1,-1))
    if signed:
        q = np.where(q >= (1 << (bits-1)), q-(1 << bits), q)
    return q

def extract_features(x):
    spec = 2*np.abs(np.fft.rfft(x, axis=1)[:, [10,20,30]])/160
    return np.column_stack((np.sqrt(np.mean(x*x, axis=1)), spec))

def raw_signal(payload, bits=12):
    return unpack_words(payload, bits, 160, True)/(1 << (bits-1))

def raw_payload(x, bits):
    scale = 1 << (bits-1)
    return pack_words(np.clip(np.rint(scale*x), -scale, scale-1), bits)

def feature_payload(f, bits):
    m = (1 << bits)-1
    return pack_words(np.clip(np.rint(m*f), 0, m), bits)

def feature_score(payload, bits):
    return unpack_words(payload, bits, 4)[:, 2]/((1 << bits)-1)

def air_ms(payload_bytes):
    uncoded_bits = 8*(payload_bytes+4)
    symbols = (uncoded_bits*7//4+95)//96
    return symbols*(base.N+base.CP)/base.FS*1000

def frozen_threshold():
    y, _, f = base.source(np.random.default_rng(31), 2000)
    grid = np.arange(12,23)/100
    losses = np.array([np.mean((base.score(f)>=t)!=y) for t in grid])
    return float(grid[np.argmin(losses)]), pd.DataFrame({"threshold":grid,"training_error":losses})

def source(seed,n):
    truth, raw, feat = base.source(np.random.default_rng(seed),n)
    x = raw_signal(raw)
    f = extract_features(x)
    assert np.array_equal(raw_payload(x,12),raw)
    assert np.array_equal(feature_payload(f,16),feat)
    return truth, x, f, base.score(feat)

def prepare(x, f, edge_score, mode, bits, new):
    if mode == "raw":
        p = raw_payload(x,bits)
        s = extract_features(raw_signal(p,bits))[:,2]
    elif mode == "features":
        p = feature_payload(f,bits)
        s = feature_score(p,bits)
    else:
        p = (edge_score>=new).astype(np.uint8)[:,None]
        s = edge_score
    return p, s

def channel(payload, seed, snr, batch=128):
    # Same upstream PHY, chunked to bound RAM; sequence numbers are local to chunks.
    rng=np.random.default_rng(seed)
    outs, oks, counts = [], [], []
    for i in range(0,len(payload),batch):
        out, ok, m = base.transmit(payload[i:i+batch],rng,snr,H)
        outs.append(out); oks.append(ok)
        counts.append((len(ok),m))
    n=len(payload)
    met = {k:sum(l*m[k] for l,m in counts)/n for k in ("ber","kbps")}
    met["evm"] = np.sqrt(sum(l*m["evm"]**2 for l,m in counts)/n)
    for k in ("lost","undetected"):
        met[k] = sum(m[k] for _,m in counts)
    met["air_ms"] = counts[0][1]["air_ms"]
    return np.concatenate(outs),np.concatenate(oks),met

def transmit_pair(x,f,edge,mode,bits,new,snr,noise_seed):
    payload,s=prepare(x,f,edge,mode,bits,new)
    out,ok,m=channel(payload,noise_seed,snr)
    qold,qnew=s>=OLD,s>=new
    if mode == "raw":
        r=extract_features(raw_signal(out,bits))[:,2]
        return r>=OLD,r>=new,ok,ok,qold,qnew,m
    if mode == "features":
        r=feature_score(out,bits)
        return r>=OLD,r>=new,ok,ok,qold,qnew,m
    # Both alarm policies need their own payload. Identical noise seed creates
    # common random numbers (paired counterfactual), not two simultaneous packets.
    po=qold.astype(np.uint8)[:,None]
    oo,oko,_=channel(po,noise_seed,snr)
    # Unexpected CRC-valid nonbinary bytes are conservatively sent for inspection.
    return oo[:,0]!=0,out[:,0]!=0,oko,ok,qold,qnew,m

def summarize(y,edge,received,loss_u,p,mode,bits,seed,snr,scenario,new):
    ro,rn,oko,okn,qo,qn,phy=received
    erased=loss_u<p
    available=okn & ~erased
    old_available=oko & ~erased
    a=ro | ~old_available
    b=rn | ~available
    ref=edge>=OLD
    e=b!=y
    harm=(ref==y)&e
    help_=(ref!=y)&~e
    oh=(a==y)&e
    oc=(a!=y)&~e
    fn=y&~b
    fp=~y&b
    n=len(y); pos=int(y.sum()); neg=n-pos
    air=phy["air_ms"]
    costs=COST_FN*fn + COST_FP*fp + COST_AIR*air + COST_FALLBACK*(~available)
    ratio=lambda num,den: float(np.sum(num)/den) if den else np.nan
    return dict(scenario=scenario,seed=seed,mode=mode,bits=bits,snr_db=snr,extra_loss=p,
                n=n,positives=pos,negatives=neg,errors=int(e.sum()),fn=int(fn.sum()),fp=int(fp.sum()),
                reference_errors=int((ref!=y).sum()),reference_fn=int((y&~ref).sum()),old_link_errors=int((a!=y).sum()),
                harmful=int(harm.sum()),corrected=int(help_.sum()),
                harmful_missed=int((harm&y).sum()),old_link_harmful=int(oh.sum()),old_link_corrected=int(oc.sum()),
                joint_both_correct=int(((a==y)&~e).sum()),joint_both_wrong=int(((a!=y)&e).sum()),
                source_new_error=ratio((edge>=new)!=y,n),quantized_error=ratio(qn!=y,n),
                quantization_disagree=ratio(qn!=(edge>=new),n),
                channel_policy_disagree=ratio(b!=qn,n),
                error=ratio(e,n),fnr=ratio(fn,pos),fpr=ratio(fp,neg),
                harmful_rate=ratio(harm,n),corrected_rate=ratio(help_,n),
                excess_error=ratio(harm,n)-ratio(help_,n),
                crc_loss=phy["lost"]/n,extra_erasure=ratio(erased,n),
                unavailable=ratio(~available,n),over_air_ms=air,latency_lower_ms=10+air,
                expected_exact_goodput_kbps=phy["kbps"]*(1-p),ber=phy["ber"],evm=phy["evm"],
                undetected=phy["undetected"],mean_cost=float(costs.mean()))

def cp_upper(k,n,alpha):
    if n==0 or k==n:return 1.
    return float(beta.ppf(1-alpha,k+1,n-k))

def cp_lower(k,n,alpha):
    if n==0 or k==0:return 0.
    return float(beta.ppf(alpha,k,n-k+1))

def audit_table(df):
    # All three modes tested on the same independent records.
    # Bonferroni across 3 modes x 3 one-sided bounds, even under mode dependence.
    alpha=ALPHA/(len(MODES)*3)
    rows=[]
    for _,r in df.iterrows():
        u=cp_upper(int(r.harmful),int(r.n),alpha)
        l=cp_lower(int(r.corrected),int(r.n),alpha)
        f=cp_upper(int(r.fn),int(r.positives),alpha)
        rows.append(dict(mode=r["mode"],n=int(r.n),positives=int(r.positives),
                         error=r.error,reference_error=r.reference_errors/r.n, reference_fnr=r.reference_fn/r.positives if r.positives else np.nan,
                         harmful=int(r.harmful),corrected=int(r.corrected),
                         harm_ucb=u,fnr=r.fnr,fnr_ucb=f,excess_ucb=u-l,
                         harm_pass=u<=HARM_LIMIT,fnr_pass=f<=FN_LIMIT,
                         excess_pass=u-l<=EXCESS_LIMIT,
                         gate="PASS" if u<=HARM_LIMIT and f<=FN_LIMIT and u-l<=EXCESS_LIMIT else "HOLD"))
    return pd.DataFrame(rows)

def self_test(new):
    y,x,f,s=source(32,16)
    for m in MODES:
        for bits in Q_GRID[m]:
            p,score=prepare(x,f,s,m,bits,new)
            out,ok,met=channel(p,7,np.inf)
            assert np.array_equal(out,p) and ok.all() and met["ber"]==0 and met["evm"]<1e-12
            assert np.isclose(met["air_ms"],air_ms(p.shape[1]))
    assert [round(air_ms(n),3) for n in (240,8,1)]==[5.184,.288,.144]
    words=np.array([[-8,-7,0,7]])
    assert np.array_equal(unpack_words(pack_words(words,4),4,4,True),words)
    assert cp_upper(0,100,.05)>0 and cp_lower(100,100,.05)<1

def explore(seeds, n, new):
    rows=[]
    for seed in seeds:
        y,x,f,edge=source(seed,n)
        loss_u=np.random.default_rng(seed+30000).random(n)
        for mi,mode in enumerate(MODES):
            for si,snr in enumerate(SNR_GRID):
                bits=DEFAULT_BITS[mode]
                noise_seed=seed*1000+mi*100+si
                received=transmit_pair(x,f,edge,mode,bits,new,snr,noise_seed)
                for p in (LOSS_GRID if snr==12 else [0.]):
                    rows.append(summarize(y,edge,received,loss_u,p,mode,bits,seed,snr,"link",new))
            for bits in Q_GRID[mode]:
                for snr in [12,np.inf]:
                    # Same noise seed as link sweep at corresponding SNR and nominal bit width.
                    si=SNR_GRID.index(snr)
                    received=transmit_pair(x,f,edge,mode,bits,new,snr,seed*1000+mi*100+si)
                    rows.append(summarize(y,edge,received,loss_u,0.,mode,bits,seed,snr,"quantization",new))
        print("Completed exploration seed",seed,flush=True)
    return pd.DataFrame(rows)

def aggregate(df):
    keys=["scenario","mode","bits","snr_db","extra_loss"]
    cols=["error","fnr","fpr","crc_loss","unavailable","ber","evm","over_air_ms",
          "mean_cost","harmful_rate","corrected_rate","excess_error","quantized_error",
          "quantization_disagree","channel_policy_disagree","source_new_error","expected_exact_goodput_kbps","undetected"]
    agg=df.groupby(keys,sort=False)[cols].agg(["mean","std"])
    agg.columns=["_".join(c) for c in agg.columns]
    out=agg.reset_index()
    return out

def figures(df, agg, au, directory):
    directory.mkdir(exist_ok=True,parents=True)
    colors={"raw":"#2463a5","features":"#007e70","alarm":"#c15c29"}
    labels={"raw":"Raw / Thô","features":"Features / Đặc trưng","alarm":"Alarm / Cảnh báo"}
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False})
    def plot_curves(ax,data,x,y,title,xlabel,ylabel):
        for mode in MODES:
            d=data[data["mode"]==mode].sort_values(x)
            v=d[y+"_mean"].to_numpy(); sd=d[y+"_std"].fillna(0).to_numpy()
            xx=d[x].to_numpy()
            ax.plot(xx,v,marker="o",color=colors[mode],label=labels[mode])
            upper=v+sd if y=="mean_cost" else np.minimum(1,v+sd)
            ax.fill_between(xx,np.maximum(0,v-sd),upper,alpha=.12,color=colors[mode])
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel);ax.grid(alpha=.22)
    d=agg[(agg.scenario=="link")&(agg.extra_loss==0)&np.isfinite(agg.snr_db)]
    fig,ax=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    plot_curves(ax[0,0],d,"snr_db","error","Decision errors / Sai quyết định","SNR (dB)","Rate")
    plot_curves(ax[0,1],d,"snr_db","fnr","Missed faults / Bỏ sót lỗi","SNR (dB)","FNR")
    plot_curves(ax[1,0],d,"snr_db","crc_loss","CRC rejection / Gói bị loại","SNR (dB)","Rate")
    plot_curves(ax[1,1],d,"snr_db","mean_cost","Illustrative cost / Chi phí giả định","SNR (dB)","Cost / record")
    ax[0,0].legend(fontsize=9);fig.suptitle("Synthetic QPSK–OFDM: mean ± seed SD / Mô phỏng")
    fig.savefig(directory/"01_snr.png",dpi=180);plt.close(fig)
    d=agg[(agg.scenario=="link")&(agg.snr_db==12)]
    fig,ax=plt.subplots(1,3,figsize=(13,4),layout="constrained")
    for a,y,t in zip(ax,("error","fnr","mean_cost"),("Decision error","Missed faults (FNR)","Illustrative cost")):
        plot_curves(a,d,"extra_loss",y,t,"Injected packet erasure probability",{"error":"Error rate","fnr":"FNR","mean_cost":"Cost / record"}[y])
    ax[0].legend(fontsize=8);fig.suptitle("Packet loss / Mất gói • SNR = 12 dB")
    fig.savefig(directory/"02_packet_loss.png",dpi=180);plt.close(fig)
    d=agg[agg.scenario=="quantization"]
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    for a,snr in zip(ax,[np.inf,12]):
        for mode in MODES:
            z=d[(d.snr_db==snr)&(d["mode"]==mode)].sort_values("bits")
            a.errorbar(z.bits,z.error_mean,yerr=z.error_std.fillna(0),marker="o",capsize=3,color=colors[mode],label=labels[mode])
        a.set(title="Noiseless / Không nhiễu" if np.isinf(snr) else "12 dB",xlabel="Bits per value (alarm: 1 semantic bit)",ylabel="Decision error");a.grid(alpha=.2)
    ax[0].legend(fontsize=8);fig.suptitle("Quantization / Lượng tử hóa")
    fig.savefig(directory/"03_quantization.png",dpi=180);plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(11,4.6),layout="constrained")
    d=agg[(agg.scenario=="link")&(agg.snr_db==12)&(agg.extra_loss==0)]
    for _,r in d.iterrows():
        ax[0].scatter(r.over_air_ms_mean,r.error_mean,s=85,color=colors[r["mode"]])
        offset={"raw":(-45,8),"features":(10,9),"alarm":(7,-14)}[r["mode"]]
        ax[0].annotate(r["mode"],(r.over_air_ms_mean,r.error_mean),xytext=offset,textcoords="offset points")
    ax[0].set(xlabel="Air time (ms)",ylabel="Error rate",title="Airtime–quality / Thời gian–chất lượng",ylim=(.075,.116));ax[0].grid(alpha=.25)
    xx=np.arange(len(au));w=.24
    for j,(k,limit,label) in enumerate([("harm_ucb",HARM_LIMIT,"Harm UCB"),("fnr_ucb",FN_LIMIT,"FNR UCB"),("excess_ucb",EXCESS_LIMIT,"Excess UCB")]):
        # Show margin to gate as common scale, not incomparable absolute limits.
        ax[1].bar(xx+(j-1)*w,au[k]-limit,w,label=label)
    ax[1].axhline(0,color="black",lw=1);ax[1].set(xticks=xx,xticklabels=au["mode"],ylabel="Upper bound minus allowed limit",title="HCLM gate / Giới hạn rủi ro");ax[1].legend(fontsize=9)
    fig.savefig(directory/"04_tradeoff_audit.png",dpi=180);plt.close(fig)
    # One illustrative held-out-from-training source batch (not the audit sample).
    truth,x,f,edge=source(32,1000)
    indices=[np.flatnonzero(~truth)[np.argmin(abs(edge[~truth]-.10))],
             np.flatnonzero(truth)[np.argmin(abs(edge[truth]-.22))]]
    fig,ax=plt.subplots(2,2,figsize=(11,6),layout="constrained")
    t=np.arange(160)/16000*1000
    freq=np.fft.rfftfreq(160,1/16000)/1000
    for j,k in enumerate(indices):
        col=["#2463a5","#c15c29"][j]
        ax[j,0].plot(t,x[k],color=col,lw=1.5)
        ax[j,0].set(xlabel="Time (ms)",ylabel="Amplitude (FS)",title=["Normal example / Mẫu thường","Fault example / Mẫu lỗi"][j])
        ax[j,1].plot(freq,2*abs(np.fft.rfft(x[k]))/160,color=col)
        ax[j,1].axvline(2,color="gray",ls="--",lw=1)
        ax[j,1].scatter([2],[f[k,2]],color=col,zorder=3)
        ax[j,1].annotate(f"2 kHz score = {f[k,2]:.3f}",(2,f[k,2]),xytext=(8,8),textcoords="offset points")
        ax[j,1].set(xlabel="Frequency (kHz)",ylabel="Amplitude (FS)",ylim=(0,.42))
    fig.suptitle("Synthetic 10 ms source windows / Dữ liệu nguồn mô phỏng")
    fig.savefig(directory/"05_source_fft.png",dpi=180);plt.close(fig)

def run(seeds_count=8, records=768, audit_records=4096, outdir="."):
    outdir=Path(outdir); rd=outdir/"results";rd.mkdir(parents=True,exist_ok=True)
    new,train=frozen_threshold();self_test(new)
    train.to_csv(rd/"threshold_training.csv",index=False)
    print("Frozen incumbent/candidate:",OLD,new,flush=True)
    seeds=list(range(101,101+seeds_count))
    df=explore(seeds,records,new)
    assert (df.joint_both_correct+df.old_link_harmful+df.old_link_corrected+df.joint_both_wrong==df.n).all()
    assert (df.errors-df.reference_errors==df.harmful-df.corrected).all()
    df.to_csv(rd/"per_seed.csv",index=False)
    agg=aggregate(df);agg.to_csv(rd/"aggregate.csv",index=False)
    # Paired error/cost differences relative to Features, at nominal PHY configuration.
    nominal=df[(df.scenario=="link")&(df.snr_db==12)&(df.extra_loss==0)]
    pairs=[]
    for metric in ["error","fnr","fpr","mean_cost","unavailable"]:
        z=nominal.pivot(index="seed",columns="mode",values=metric)
        for m in ("raw","alarm"):
            diff=z[m]-z["features"]
            pairs.append({"metric":metric,"contrast":m+" - features","mean_paired_difference":diff.mean(),
                          "seed_sd":diff.std(),"seeds":len(diff)})
    pd.DataFrame(pairs).to_csv(rd/"paired_nominal.csv",index=False)
    # Cost sensitivity: no refitting and no use of audit results.
    cost_rows=[]
    for (snr,loss,mode),g in df[df.scenario=="link"].groupby(["snr_db","extra_loss","mode"]):
        for cfn in [1.,5.,10.,20.]:
            for cair in [0.,.05,.2]:
                value=cfn*g.fn/g.n + COST_FP*g.fp/g.n + cair*g.over_air_ms + COST_FALLBACK*g.unavailable
                cost_rows.append(dict(snr_db=snr,extra_loss=loss,mode=mode,cost_fn=cfn,cost_per_air_ms=cair,
                                      mean_cost=value.mean(),seed_sd=value.std()))
    pd.DataFrame(cost_rows).to_csv(rd/"cost_sensitivity.csv",index=False)
    # Independent held-out audit; no tuning or selection on these data.
    y,x,f,edge=source(AUDIT_SEED,audit_records)
    loss=np.random.default_rng(AUDIT_SEED+30000).random(audit_records)
    rows=[]
    for mi,m in enumerate(MODES):
        bits=DEFAULT_BITS[m]
        r=transmit_pair(x,f,edge,m,bits,new,AUDIT_SNR,AUDIT_SEED*1000+mi*100+3)
        rows.append(summarize(y,edge,r,loss,AUDIT_LOSS,m,bits,AUDIT_SEED,AUDIT_SNR,"audit",new))
    ad=pd.DataFrame(rows);ad.to_csv(rd/"audit_raw.csv",index=False)
    au=audit_table(ad);au.to_csv(rd/"audit_bounds.csv",index=False)
    config=dict(synthetic=True,source_commit="4ccb7fca",source_blob="dd085450009c196191c3b04a4dfc2f742fb02a4f",
                training_seed=31,exploration_seeds=seeds,records_per_seed=records,audit_seed=AUDIT_SEED,audit_records=audit_records,
                incumbent_threshold=OLD,candidate_threshold=new,snr_db=[str(s) for s in SNR_GRID],loss_grid=LOSS_GRID,
                quantization_grid=Q_GRID,nominal_bits=DEFAULT_BITS,audit_snr=AUDIT_SNR,audit_loss=AUDIT_LOSS,
                gate_limits={"harm":HARM_LIMIT,"fnr":FN_LIMIT,"excess":EXCESS_LIMIT},family_alpha=ALPHA,
                costs={"FN":COST_FN,"FP":COST_FP,"per_air_ms":COST_AIR,"fallback":COST_FALLBACK},
                versions={"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,"pandas":pd.__version__})
    (rd/"config.json").write_text(json.dumps(config,indent=2),encoding="utf-8")
    figures(df,agg,au,outdir/"figures")
    print(au.to_string(index=False),flush=True)
    return df,agg,au

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds",type=int,default=8)
    p.add_argument("--records",type=int,default=768)
    p.add_argument("--audit-records",type=int,default=4096)
    p.add_argument("--outdir",default=".")
    a=p.parse_args()
    if min(a.seeds,a.records,a.audit_records)<1: p.error("positive sample sizes required")
    run(a.seeds,a.records,a.audit_records,a.outdir)
