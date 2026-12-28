"""Reproducible synthetic experiments. No hardware or private data required."""
from pathlib import Path
import numpy as np
from scipy import signal, special
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures'; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(2026)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130})
results={}
def save(name,xlabel,ylabel):
    plt.xlabel(xlabel);plt.ylabel(ylabel);plt.grid(alpha=.22);plt.tight_layout()
    plt.savefig(OUT/(name+'.png'),dpi=140);plt.close()
def fig(): plt.figure(figsize=(7,3.3))
def h2(p):
    p=np.asarray(p,dtype=float);return -(special.xlogy(p,p)+special.xlogy(1-p,1-p))/np.log(2)
# 1: alias
t=np.arange(80)/10000; x=np.cos(2*np.pi*7000*t); y=np.cos(2*np.pi*3000*t)
assert np.allclose(x,y);fig();plt.plot(t*1000,x,'o-',label='7 kHz');plt.plot(t*1000,y,'x',label='3 kHz');plt.legend();save('alias','Time (ms)','Sample amplitude')
# 2: PCM
x=np.linspace(-.99,.99,3000);fig()
for b in (3,5,8):
    d=2/2**b; q=-1+d*(np.floor((x+1)/d)+.5);plt.plot(x,q-x,label=f'{b} bits');results[f'quantization_{b}_rms']=float(np.sqrt(np.mean((q-x)**2)))
plt.legend();save('pcm','Input (V)','Quantization error (V)')
# 3: filters
fig();n=np.arange(80)
for a in [.5,.8,.95]:plt.plot(n,1-a**(n+1),label=f'a={a}')
plt.legend();save('step','Sample','Step response')
# 4: FFT leakage
fig();n=np.arange(256);fs=8000;x=np.cos(2*np.pi*1015*n/fs)
for name,w in [('Rectangular',np.ones(256)),('Hann',signal.windows.hann(256,sym=False))]:
    f=np.fft.rfftfreq(2048,1/fs);p=np.abs(np.fft.rfft(x*w,2048))/sum(w);plt.plot(f,20*np.log10(np.maximum(p,1e-8)),label=name)
plt.xlim(600,1500);plt.ylim(-85,0);plt.legend();save('fft','Frequency (Hz)','Magnitude (dB)')
# 5: FIR/IIR
fig();b=signal.firwin(41,2000,fs=20000);sos=signal.butter(4,2000,fs=20000,output='sos')
f,h=signal.freqz(b,fs=20000);g,j=signal.sosfreqz(sos,fs=20000);plt.plot(f,20*np.log10(np.maximum(abs(h),1e-8)),label='FIR, 41 taps');plt.plot(g,20*np.log10(np.maximum(abs(j),1e-8)),label='IIR, order 4');plt.ylim(-90,5);plt.legend();save('filter','Frequency (Hz)','Gain (dB)')
# 6: noise
fig();u=rng.normal(size=32768)
for a in [0,.8,-.5]:
    x=signal.lfilter([1],[1,-a],u)[1000:];f,p=signal.welch(x,nperseg=512);plt.semilogy(f,p,label=f'a={a}')
plt.legend();save('noise','Frequency (cycles/sample)','PSD')
# 7: entropy
p=np.linspace(0,1,401);fig();plt.plot(p,h2(p),label='Binary entropy');plt.plot(p,1-h2(p),label='BSC capacity');plt.legend();save('entropy','Probability / crossover','Bits')
assert np.isclose(h2(.5),1) and np.isclose(h2(0),0)
# 8: AWGN capacity
s=np.linspace(-15,30,200);fig();plt.plot(s,np.log2(1+10**(s/10)));save('capacity','SNR (dB)','Capacity (bit/s/Hz)')
# 9: repetition
p=np.linspace(0,.5,200);fig();plt.plot(p,p,label='Uncoded');plt.plot(p,3*p*p*(1-p)+p**3,label='3-fold repetition');plt.legend();save('coding','Independent crossover','Decoded bit error')
assert np.isclose(3*.1**2*.9+.1**3,.028)
# 10: BPSK
s=np.arange(0,9,2);ber=[];n=200000
for d in s:
    g=10**(d/10);bits=rng.integers(0,2,n);z=2*bits-1+rng.normal(scale=np.sqrt(1/(2*g)),size=n);ber.append(np.mean((z>0)!=bits))
theory=.5*special.erfc(np.sqrt(10**(s/10)));results['bpsk_ber']=dict(zip(map(str,s),map(float,ber)))
fig();plt.semilogy(s,theory,'-',label='Theory');plt.semilogy(s,np.maximum(ber,.5/n),'o',label='200,000 bits/point (floor for zero)');plt.legend();save('bpsk','Eb/N0 (dB)','Bit error probability')
# 11: constellation and offset
bits=rng.integers(0,2,(200,2));x=((2*bits[:,0]-1)+1j*(2*bits[:,1]-1))/np.sqrt(2);fig();z=x+rng.normal(scale=.13,size=200)+1j*rng.normal(scale=.13,size=200);plt.scatter(z.real,z.imag,s=9,label='Synchronized');z2=z*np.exp(1j*.06*np.arange(200));plt.scatter(z2.real,z2.imag,s=8,alpha=.45,label='Frequency offset');plt.axis('equal');plt.legend();save('constellation','I','Q')
# 12: OFDM cyclic prefix with noise-free channel
N=64;h=np.array([1,.3+.2j,0,0,.4]);X=(rng.choice([-1,1],(120,N))+1j*rng.choice([-1,1],(120,N)))/np.sqrt(2);x=np.fft.ifft(X,axis=1);H=np.fft.fft(h,N)
evm=[]
for cp in range(9):
    tx=np.concatenate([np.concatenate([a[-cp:],a]) if cp else a for a in x]);rx=np.convolve(tx,h)[:len(tx)].reshape(-1,N+cp)[:,cp:];Y=np.fft.fft(rx,axis=1)/H;evm.append(float(np.sqrt(np.mean(abs(Y-X)**2))))
assert evm[4]<1e-12
fig();plt.semilogy(range(9),np.maximum(evm,1e-16),'o-');plt.axvline(4,ls='--',color='gray');save('ofdm','Prefix samples','RMS EVM (noise-free)')
results['ofdm_evm']=evm
# 13: MIMO
fig();snr=np.linspace(-10,30,150);rho=10**(snr/10)
for name,H in [('Independent',np.eye(2)),('Rank one',np.ones((2,2))/np.sqrt(2))]:
    eig=np.linalg.eigvalsh(H@H.T);plt.plot(snr,np.sum(np.log2(1+rho[:,None]*eig/2),axis=1),label=name)
plt.legend();save('mimo','Total SNR (dB)','Capacity (bit/s/Hz)')
# 14: LMS scalar identification
fig();n=300;x=rng.normal(size=n);y=.7*x+rng.normal(scale=.1,size=n)
for mu in [.01,.1,.4]:
    w=0;ws=[]
    for a,b in zip(x,y):w+=mu*a*(b-w*a);ws.append(w)
    plt.plot(ws,label=f'step={mu}')
plt.axhline(.7,color='k',ls='--');plt.legend();save('lms','Update','Channel estimate')
# 15: numerology
fig();mu=np.arange(5);plt.bar(mu,1000/(15*2**mu));save('numerology','Numerology index','Useful symbol duration (microseconds)')
# 16: finite independent paired audit
truth=rng.integers(0,2,1000);old=truth.copy();new=truth.copy();old[:80]^=1;new[:45]^=1;new[80:95]^=1
neg=int(np.sum((old==truth)&(new!=truth)));pos=int(np.sum((old!=truth)&(new==truth)));assert (neg,pos)==(15,35)
fig();plt.bar(['Both wrong','New errors','Corrected','Both correct'],[45,neg,pos,905]);save('audit','Paired outcome','Windows');results['paired_audit']={'old_errors':80,'candidate_errors':60,'negative_flips':neg,'positive_flips':pos}
import json
(ROOT/'results.json').write_text(json.dumps(results,indent=2))
print('16 figures; invariant checks passed.')
