"""Band-compressed resynthesis from user-supplied audio and recorded taps."""
import numpy as np
from scipy import signal, ndimage
import subprocess
FS, HOP, WINDOW, FFT = 24000,120,960,2048
BANDS = np.array([0,3,6,9,11,13,16,19,22,26,30,35,41,46,51,55,61,65,70,75,80,85,89,94,99,105,110,118,126,134,142,151,160,171,182,194,206,217,231,245,259,275,293,312,332,355,379,402,427,454,484,515,548,583,620,659,698,736,775,814,851,888,927,969,1024])
def decode(path, chans=1):
    cmd=['ffmpeg','-v','error','-i',str(path),'-vn','-ac',str(chans),'-ar',str(FS),'-f','f32le','-']
    return np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,chans).copy()
def analyze_taps(x):
    x=signal.sosfiltfilt(signal.butter(3,[110,9500],fs=FS,btype='bandpass',output='sos'),x).astype('f4')
    e=np.sqrt((x[:len(x)//HOP*HOP].reshape(-1,HOP)**2).mean(axis=1))
    ratio=e/(ndimage.percentile_filter(e,45,size=43)+.00025)
    p,_=signal.find_peaks(e*np.minimum(ratio,12),distance=19,prominence=.009)
    p=[k for k in sorted(p,key=lambda k:e[k]*min(ratio[k],9),reverse=True) if .1<k*HOP/FS<len(x)/FS-.25 and ratio[k]>2][:18]
    if not p: raise ValueError('Tap source needs audible, isolated impacts.')
    bank=np.stack([x[k*HOP-240:k*HOP+720]*signal.windows.tukey(WINDOW,.22) for k in p]).astype('f4')
    return np.asarray(p)*HOP/FS, bank
def transform(x):
    return signal.stft(x,fs=FS,nperseg=WINDOW,noverlap=WINDOW-HOP,nfft=FFT)[2]
def inverse(x):
    return signal.istft(x,fs=FS,nperseg=WINDOW,noverlap=WINDOW-HOP,nfft=FFT)[1]
def band_edges(mode):
    return BANDS if mode=='64u' else np.arange(int(mode)+1)* (1024//int(mode))
def bin_levels(A, edges):
    return np.stack([np.sqrt(np.mean(A[l:r]**2,axis=0)) for l,r in zip(edges[:-1],edges[1:])])
def expand(A,e):
    if len(e)==1025: return A
    levels=bin_levels(A,e)
    centers=(e[1:]+e[:-1]-1)/2
    ix=np.arange(1024); j=np.clip(np.searchsorted(centers,ix)-1,0,len(centers)-2)
    u=np.clip((ix-centers[j])/(centers[j+1]-centers[j]),0,1).astype('f4')
    return levels[j]*(1-u[:,None])+levels[j+1]*u[:,None]
def reconstruct(x, mode, bank, iterations, seed):
    # The target waveform supplies magnitudes and onset timings; never mix its original phase or PCM here.
    A=np.abs(transform(x))
    rng=np.random.default_rng(seed)
    peak=np.sum(np.abs(np.diff(A,axis=1,prepend=A[:,:1])),axis=0)
    sid=np.empty(A.shape[1],dtype=int); cur=0; ceiling=np.percentile(peak,90)
    for i in range(len(sid)):
        if i%23==0 or peak[i]>ceiling: cur=int(rng.integers(len(bank)))
        sid[i]=cur
    S=np.fft.rfft(bank,n=FFT,axis=1).T
    samp=np.abs(S).astype('f4')
    picked=ndimage.gaussian_filter(samp[:,sid],(1.8,3.0))
    picked/=np.maximum(np.mean(picked,axis=1,keepdims=True),.015)
    med=np.maximum(.15, np.median(samp,axis=1))
    f=np.fft.rfftfreq(FFT,1/FS)
    color=(med/np.percentile(med,68))[:,None]**.26*np.clip(picked,.12,3.4)**.34
    color*=((1/(1+(f/9700)**8))*(1/(1+(80/np.maximum(f,1))**6)))[:,None]
    mag=np.pad(expand(A[1:],band_edges(mode)),((1,0),(0,0)))*color
    mag=mag.astype('f4',copy=False)
    phase=np.angle(S[:,sid])+rng.uniform(-np.pi,np.pi,(FFT//2+1,1))
    z=mag*np.exp(1j*phase).astype('c8')
    previous=0
    for _ in range(iterations):
        st=transform(inverse(z))
        delta=st-.7*previous
        previous=st
        z=mag*delta/np.maximum(np.abs(delta),1e-9)
    y=inverse(z)[:len(x)]
    p,_=signal.find_peaks(peak,distance=20,prominence=np.percentile(peak,83))
    decay=np.exp(-np.arange(720)/170)
    for frame in p:
        at=frame*HOP; n=min(len(decay),len(y)-at)
        if n>0: y[at:at+n]+=bank[sid[frame],240:240+n]*decay[:n]*.095
    # Normalize gently against the same segment of the supplied track, not against a fixed peak.
    gain=np.clip(np.sqrt(np.mean(x*x)/(np.mean(y*y)+1e-9)),.48,2.5)
    return (y*gain).astype('f4'),sid
def make_mix(stereo, bank, stages, iterations=66):
    if len(stereo)<WINDOW: raise ValueError('Reference audio is too short.')
    mono=stereo.mean(axis=1); mixed=stereo.copy()
    taps=np.full((len(stereo)+HOP-1)//HOP,-1,dtype=np.int16)
    for i,(sec,mode) in enumerate(stages):
        if mode=='original':continue
        beg=round(sec*FS/HOP)
        end=(round(stages[i+1][0]*FS/HOP) if i+1<len(stages) else len(taps))
        for a in range(beg,end,1600):
            b=min(end,a+1600); left=max(0,a-90); right=min(len(taps),b+90)
            render_start=max(0,a-9); render_end=min(len(taps),b+9)
            x=mono[left*HOP:right*HOP]
            y,ids=reconstruct(x,mode,bank,iterations,2026+a)
            j=render_start*HOP; k=min(len(mono),render_end*HOP)
            sl=(render_start-left)*HOP; cut=y[sl:sl+k-j]
            n=len(cut); w=np.ones(n,dtype='f4')
            m=min(n,18*HOP)
            if m and a>beg:
                w[:m]=np.linspace(0,1,m,dtype='f4')**1.0
            elif m and a==beg:
                m=min(n,18*HOP) if j else 0
                if m: w[:m]=.5-.5*np.cos(np.linspace(0,np.pi,m))
            mixed[j:j+n]*=(1-w[:,None]); mixed[j:j+n]+=cut[:,None]*w[:,None]
            count=min(len(taps)-a,b-a)
            taps[a:a+count]=ids[a-left:a-left+count]
        print('audio stage',sec,mode,flush=True)
    # Soft protection only above 0.90, so the original comparison stays at its input loudness.
    mixed=np.sign(mixed)*np.where(np.abs(mixed)<=.90,np.abs(mixed),.90+.09*np.tanh((np.abs(mixed)-.90)/.09))
    return mixed.astype('f4'),taps

