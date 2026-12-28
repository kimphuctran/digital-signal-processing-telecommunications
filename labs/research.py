"""DSP research practicum, Chapters 19–24. All trials use generated data.

Run python labs/research.py from the repository. No network or GPU is needed.
The model is deliberately smaller than ATRAF. Only its last linear map is fit.
"""
from pathlib import Path
import json
import numpy as np
from scipy.special import softmax
from scipy.stats import beta as beta_dist
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.grid': False,
                     'axes.prop_cycle': plt.cycler(color=['#165d80','#ce581b','#288673'])})

def save(fig, name):
    fig.tight_layout(pad=0.8)
    fig.savefig(OUT/(name+'.png'), dpi=160, facecolor='white')
    plt.close(fig)

def burst():
    n = np.arange(256)
    x = .8*np.sin(2*np.pi*32*n/256)
    x[32:96] += np.cos(2*np.pi*64*n[32:96]/256)
    y = np.roll(x,128)
    assert np.allclose(abs(np.fft.rfft(x)),abs(np.fft.rfft(y)))
    def profile(z):
        frames=np.lib.stride_tricks.sliding_window_view(z,64)[::8]
        return abs(np.fft.rfft(frames,axis=1)[:,16])/32
    px,py=profile(x),profile(y)
    fig,ax=plt.subplots(2,1,figsize=(6.15,3.55))
    ax[0].plot(n,x,lw=.8,label='A')
    ax[0].plot(n,y,lw=.8,label='B',alpha=.8)
    ax[0].legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,frameon=False)
    ax[0].set(xlabel='Sample n',ylabel='Amplitude')
    for p,label in [(px,'A'),(py,'B')]:
        ax[1].plot(8*np.arange(len(p)),p,marker='.',label=label)
    ax[1].set(xlabel='First sample of 64-point frame',ylabel='64 Hz amplitude')
    ax[1].legend(ncol=2)
    save(fig,'burst')
    return [int(np.argmax(p)*8) for p in (px,py)]

def mix(x):
    return np.fft.fft2(x,axes=(-2,-1),norm='ortho').real

def reverse2(x):
    return np.roll(x[...,::-1,::-1],(1,1),axis=(-2,-1))

def check_mixer():
    x=np.zeros((4,4))
    x[1,1]=1.
    z=np.fft.fft2(x,norm='ortho')
    early=np.fft.fft(np.fft.fft(x,axis=0,norm='ortho').real,axis=1,norm='ortho').real
    assert np.isclose(z.real[1,1],-.25) and abs(early[1,1])<1e-12
    a=x-reverse2(x)
    assert np.allclose(mix(a),0)
    rng=np.random.default_rng(763)
    for shape in ((3,5),(4,4),(16,4)):
        v=rng.normal(size=shape)
        assert np.allclose(mix(mix(v)),(v+reverse2(v))/2)
        assert np.isclose(np.vdot(mix(v),mix(v)),np.vdot(v,mix(mix(v))))
    fig,ax=plt.subplots(1,3,figsize=(6.25,2.4))
    for plot,m,title in zip(ax,[x,z.real,early],['Input','Real part last','Real part too early']):
        plot.imshow(m,cmap='RdBu',vmin=-max(abs(m.ravel())),vmax=max(abs(m.ravel())))
        plot.set(xticks=range(4),yticks=range(4),title=title)
        for (i,j),v in np.ndenumerate(m):
            plot.text(j,i,'0' if abs(v)<1e-10 else f'{v:g}',fontsize=8,ha='center',va='center',
                      color='white' if abs(v)>.2 else 'black')
    save(fig,'mixer')
    return {'correct':float(z.real[1,1]),'early':float(early[1,1]),'odd_norm':float(np.linalg.norm(mix(a)))}

MASK=slice(7,9)
def signals(rng,n,rate=1.,fault=False):
    """Independent windows. Each row has 16 time steps and 4 channels."""
    t=np.arange(16)[None,:,None]
    phase=rng.uniform(-np.pi,np.pi,(n,1,1))
    u=2*np.pi*rate*t/16+phase
    x=np.concatenate([np.cos(u),np.sin(u),np.cos(2*u),np.sin(2*u)],axis=2)
    x+=rng.normal(0,.085,x.shape)
    if fault:
        x[:,MASK,0]+=.52
    return x

def ln(x):
    return (x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-5)

def design(x,mode):
    """Hide the target before *every* path, including the skip connection."""
    z=x.copy()
    z[:,MASK]=0
    k=np.arange(16)[:,None]
    pos=.3*np.cos(2*np.pi*k*np.arange(1,5)[None,:]/16)
    z=z+pos
    if mode!='raw':
        scores=z@z.transpose(0,2,1)/2.
        scores[:,:,MASK]=-np.inf
        z=ln(z+softmax(scores,axis=2)@z)
    if mode=='hybrid':
        z=ln(z+mix(z))
    return np.column_stack([z.reshape(len(x),-1),np.ones(len(x))])

def target(x):
    return x[:,MASK,:].reshape(len(x),-1)

def fit(x,mode):
    d=design(x,mode)
    gram=d.T@d+.1*np.eye(d.shape[1])
    return np.linalg.solve(gram,d.T@target(x))

def score(x,w,mode):
    return np.linalg.norm(target(x)-design(x,mode)@w,axis=1)

def reconstruction():
    rng=np.random.default_rng(202612)
    train,cal=signals(rng,800),signals(rng,399)
    batches=[signals(rng,500,f,t) for f in (1.,1.15) for t in (False,True)]
    result={}
    for mode in ('raw','attention','hybrid'):
        w=fit(train,mode)
        fake=train.copy()
        fake[:,MASK]+=100
        assert np.allclose(design(fake,mode),design(train,mode))
        q=float(np.sort(score(cal,w,mode))[379])
        rates=[float(np.mean(score(x,w,mode)>q)) for x in batches]
        result[mode]=dict(zip(['threshold','fpr','tpr','shift_fpr','shift_tpr'],[q]+rates))
    fig,axs=plt.subplots(1,2,figsize=(6.25,2.75),sharey=True)
    for ax,pre,tit in zip(axs,['','shift_'],['Reference speed','Speed +15%']):
        for j,key in enumerate(['fpr','tpr']):
            ax.bar(np.arange(3)+.33*(j-.5),[v[pre+key] for v in result.values()],.33,label=key.upper())
        ax.set(ylim=(0,1.08),title=tit,xticks=range(3),xticklabels=['Raw','Attention','Hybrid'])
    axs[0].set_ylabel('Proportion')
    axs[1].legend(fontsize=8,loc='center left',bbox_to_anchor=(1,.5),frameon=False)
    save(fig,'shift')
    return result

def fed():
    rng=np.random.default_rng(552)
    clients=[signals(rng,600,1.),signals(rng,200,1.15)]
    w=np.stack([fit(x,'hybrid') for x in clients])
    avg=np.average(w,axis=0,weights=list(map(len,clients)))
    pooled=fit(np.concatenate(clients),'hybrid')
    check=[signals(rng,250,f) for f in [1.,1.15]]
    return {k:[float(np.mean(score(x,a,'hybrid')**2)) for x in check]
            for k,a in [('local_A',w[0]),('local_B',w[1]),('averaged',avg),('pooled',pooled)]}

def entropy_grad(z,nu=1.):
    if z.ndim!=2 or len(z)<2 or z.shape[1]<1 or nu<=0:
        raise ValueError('Need m>=2, p>=1, nu>0.')
    m,p=z.shape
    zc=z-z.mean(0)
    c=zc.T@zc/(m-1)
    sign,logdet=np.linalg.slogdet(np.eye(p)+c/nu)
    assert sign>0
    return float(logdet/(2*p)),np.linalg.solve(c+nu*np.eye(p),zc.T).T/(p*(m-1))

def control():
    rng=np.random.default_rng(16)
    z=rng.normal(size=(11,4))
    delta=rng.normal(size=z.shape)
    h,d=entropy_grad(z)
    eps=1e-5
    fd=(entropy_grad(z+eps*delta)[0]-entropy_grad(z-eps*delta)[0])/(2*eps)
    assert abs(fd-np.sum(delta*d))<1e-8
    u=np.array([-1.,0.,1.])[:,None]
    v=np.array([1.,-2.,1.])[:,None]/np.sqrt(3)
    z=np.hstack([u,2*v])
    k=z.copy()
    k[:,1]=0
    assert np.allclose(z[:,0],k[:,0])
    before,after=entropy_grad(z)[0],entropy_grad(k)[0]
    assert np.isclose(before-after,np.log(5)/4)
    def values(theta):
        x,y=theta
        return np.array([((1+x)**2+y*y)/2,entropy_grad((1-2*x+4*y)*u)[0],(y-.5)**2])
    coeff=.41
    w=np.array([coeff-1,-2*coeff])
    changes={}
    for eta in (.02,.1):
        diff=values(eta*w)-values(np.zeros(2))
        changes[str(eta)]={'change':diff.tolist(),'pass':bool(np.all(diff<=eta*np.array([-.5,-1.,.84])))}
    assert changes['0.02']['pass'] and not changes['0.1']['pass']
    fig,ax=plt.subplots(1,2,figsize=(6.3,2.95))
    lam=np.logspace(-3,3,200)
    ax[0].semilogx(lam,lam/(lam+1)**2)
    ax[0].scatter([1],[.25],s=20,color='#ce581b')
    ax[0].set(xlabel='Eigenvalue (noise variance = 1)',ylabel='Spectral weight')
    b=np.linspace(.25,.6,160)
    ax[1].plot(b,1-b,label='Task decrease')
    ax[1].plot(b,5*b-1,label='Proxy decrease')
    ax[1].plot(b,2*b,label='Risk increase')
    ax[1].axvspan(.4,.42,alpha=.17,color='green')
    ax[1].legend(fontsize=8,loc='upper left')
    ax[1].set(xlabel='Coefficient',ylabel='Rate')
    save(fig,'control')
    return {'proxy':[before,after],'finite_diff_error':float(abs(fd-np.sum(delta*d))),
            'local_interval':[.4,.42],'steps':changes}

def audit():
    # Predeclared, independent Bernoulli units for this illustrative bound.
    def upper(k,n,alpha=.05):
        return 1. if k==n else float(beta_dist.ppf(1-alpha,k+1,n-k))
    assert upper(0,250)>.01 and upper(0,400)<.01
    return {'upper95':{str(n):upper(0,n) for n in (250,400)},
            'upper_joint':{str(n):upper(0,n,.025) for n in (250,400)},
            'first_n_1pct':int(np.ceil(np.log(.05)/np.log(.99)))}

def run():
    return dict(burst=burst(),mixer=check_mixer(),models=reconstruction(),
                federated=fed(),hclm=control(),audit=audit())

if __name__=='__main__':
    data=run()
    payload=json.dumps(data,indent=2,allow_nan=False)
    (ROOT/'research_results.json').write_text(payload+'\n')
    print(payload)
