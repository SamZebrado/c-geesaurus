"""Add a dry source demonstration and optional original illustrated credits to a render."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy.io import wavfile
from sound import FS, decode

W,H,FPS=1280,720,24

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--core',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--art',type=Path,help='Optional local original illustration, no third-party artwork.')
    p.add_argument('--intro-start',type=float,default=0)
    p.add_argument('--intro-duration',type=float,default=4.5)
    p.add_argument('--credit-duration',type=float,default=3.5)
    p.add_argument('--font',default='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    p.add_argument('--font-index',type=int,default=2)
    a=p.parse_args()
    if min(a.intro_duration,a.credit_duration)<=0 or a.intro_start<0:raise ValueError('Invalid segment duration.')
    c=json.loads(a.config.read_text())
    out=a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='.finish-') as tp:
        d=Path(tp)
        ff_audio=['ffmpeg','-v','error','-y']
        fn={'dry':d/'intro.wav','intro':d/'intro.mp4','credit':d/'credit.png'}
        frame_count=round(a.intro_duration*FPS)
        frames=sp.check_output(['ffmpeg','-v','error','-ss',str(a.intro_start),'-i',c['tap_video'],'-t',str(frame_count/FPS),'-map','0:v:0','-vf','fps=24,scale=334:594','-threads','2','-pix_fmt','rgb24','-f','rawvideo','-'])
        frames=np.frombuffer(frames,'u1').reshape(-1,594,334,3)
        if len(frames)<frame_count-1:raise ValueError('Not enough privacy-masked video for the requested intro.')
        s=round(a.intro_start*FS);count=round(frame_count/FPS*FS)
        waveform=decode(c['tap_audio'])[:,0]
        if s+count>len(waveform):raise ValueError('Not enough source audio for the requested intro.')
        y=waveform[s:s+count].copy()
        # Only fade the cut edges. Preserve actual transient timing and do not overlay music.
        n=round(FS*.012)
        y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
        peak=np.max(np.abs(y))
        if peak>0:y*=min(2.5,.72/peak)
        wavfile.write(fn['dry'],FS,np.int16(np.clip(y,-1,1)*32767))
        f={i:ImageFont.truetype(a.font,i,index=a.font_index) for i in (16,17,19,22,24,28,32,36,43)}
        def tx(dr,x0,y0,text,i,col,anchor='la'):
            dr.text((x0,y0),text,font=f[i],fill=col,anchor=anchor)
        cream,muted,accent=(246,237,214),(161,188,174),(118,224,186)
        ylevels=np.max(np.abs(y[:len(y)//180*180].reshape(180,-1)),axis=1)
        sp1=sp.Popen(ff_audio+['-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-threads','3','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(fn['intro'])],stdin=sp.PIPE)
        for i in range(frame_count):
            img=Image.fromarray(frames[min(i,len(frames)-1)])
            canvas=ImageOps.fit(img,(W,H),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(30))
            canvas=Image.blend(canvas,Image.new('RGB',(W,H),(12,30,28)),.88)
            dr=ImageDraw.Draw(canvas)
            dr.rounded_rectangle((469,57,811,663),22,fill=(8,23,23),outline=(109,143,135),width=2)
            matte=Image.new('L',img.size);ImageDraw.Draw(matte).rounded_rectangle((0,0,333,593),19,fill=255)
            canvas.paste(img,(473,63),matte)
            tx(dr,64,184,'［ 录音素材 01 ］',19,accent)
            tx(dr,63,221,'先听几声原响',43,cream)
            tx(dr,64,286,'这一段没有加歌。',24,muted)
            tx(dr,854,225,'这个声音从哪儿来',24,cream)
            tx(dr,854,271,'一只马桶盖缓降器',22,muted)
            tx(dr,854,385,'时间  /  原始敲击',17,muted)
            for j,v in enumerate(ylevels):
                x=853+j*344/(len(ylevels)-1)
                h=3+32*np.sqrt(v/max(peak,1e-9))
                color=accent if j/len(ylevels)<=i/frame_count else (58,93,82)
                dr.line((x,450-h,x,450+h),fill=color,width=2)
            dr.line((64,673,1216,673),fill=(58,86,81),width=1)
            dr.line((64,673,64+1152*(i+1)/frame_count,673),fill=accent,width=2)
            sp1.stdin.write(canvas.tobytes())
        sp1.stdin.close()
        if sp1.wait():raise RuntimeError('Intro render failed.')
        args=ff_audio+['-i',str(fn['intro']),'-i',str(fn['dry']),'-i',str(a.core)]
        meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(a.core)]))
        core_seconds=float(meta['format']['duration'])
        if a.art:
            art=ImageOps.fit(Image.open(a.art).convert('RGB'),(W,H),Image.Resampling.LANCZOS)
            over=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(over)
            # Only shade the text zone; preserve the artwork everywhere else.
            for j in range(470,720):
                alpha=round(190*min(1,(j-470)/130))
                dr.line((0,j,W,j),fill=(8,26,25,alpha),width=1)
            tx(dr,640,536,'缓降器猫猫乐团',36,cream,'mm')
            tx(dr,640,598,'双爪敲键的灵感：Bongo Cat（StrayRogue / DitzyFlama）',22,cream,'mm')
            tx(dr,640,642,'猫咪形象与片尾插画为本片原创 · C. Geesaurus',17,muted,'mm')
            Image.alpha_composite(art.convert('RGBA'),over).convert('RGB').save(fn['credit'])
            args+=['-loop','1','-framerate','24','-t',str(a.credit_duration),'-i',str(fn['credit'])]
            splice=round((core_seconds-a.credit_duration)*FPS)/FPS
            # Replace the original silent end card with this artwork, leaving the song untouched.
            v=f'[2:v]trim=end={splice},setpts=PTS-STARTPTS[c];[3:v]setpts=PTS-STARTPTS[art];[0:v][c][art]concat=n=3:v=1:a=0[v]'
        else:v='[0:v][2:v]concat=n=2:v=1:a=0[v]'
        filt=v+';[1:a]aformat=sample_rates=24000:channel_layouts=stereo[a1];[2:a]aformat=sample_rates=24000:channel_layouts=stereo[a2];[a1][a2]concat=n=2:v=0:a=1[a]'
        args+=['-filter_complex_threads','2','-filter_complex',filt,'-map','[v]','-map','[a]','-map_metadata','-1','-c:v','libx264','-threads','4','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(out)]
        sp.run(args,check=True)
if __name__=='__main__':main()

