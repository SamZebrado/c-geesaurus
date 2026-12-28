"""Generic calibration signals and color cards. No original media."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import chirp

def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else 'demo').resolve()
    d.mkdir(parents=True,exist_ok=True)
    fs=24000
    t=np.arange(14*fs)/fs
    sweep=.17*chirp(t,100,t[-1],3400)*(.6+.4*np.cos(2*np.pi*.7*t))
    taps=np.zeros_like(t)
    rng=np.random.default_rng(44)
    for at in np.arange(.45,13.4,.38):
        at=round(at*fs); n=1400
        taps[at:at+n]+=.72*np.exp(-np.arange(n)/230)*rng.uniform(-1,1,n)
    for name,data in [('calibration.wav',sweep),('impulses.wav',taps)]:
        wavfile.write(d/name,fs,np.int16(np.clip(data,-1,1)*32767))
    for name,size,color in [('picture.mp4','688x386','0x295851'),('closeup.mp4','162x288','0x72514e')]:
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={color}:s={size}:r=24:d=14','-threads','2','-c:v','libx264','-pix_fmt','yuv420p',str(d/name)],check=True)
    c=dict(song=str(d/'calibration.wav'),tap_audio=str(d/'impulses.wav'),flat_video=str(d/'picture.mp4'),tap_video=str(d/'closeup.mp4'),stages=[[0,'original'],[1,'1024'],[2,'512'],[3,'256'],[4,'128'],[5,'64'],[6,'64u']],cats_at=8,video_offset=0)
    (d/'fixture.json').write_text(json.dumps(c,indent=2))
if __name__=='__main__':main()

