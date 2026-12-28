"""Make a private 16:9 video; inputs are supplied locally and are never downloaded."""
import argparse, json, math, re, subprocess as sp, sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
from sound import FS,HOP,FFT,BANDS,decode,analyze_taps,make_mix,bin_levels,band_edges
from cats import paint_cat
W,H=1280,720
BG=(13,26,27); PANEL=(21,39,39); LINE=(57,85,80); PAPER=(245,235,210)
MUTED=(157,184,171); TEAL=(116,225,184); GOLD=(250,201,126)
RESAMPLE=Image.Resampling.LANCZOS
MODES=['original','1024','512','256','128','64','64u']
MODE_TITLE=['原曲','1,024 格','512 格','256 格','128 格','64 格等宽','64 格不等宽']
MODE_NOTE=['先听原曲，认一下它的声音。','从这么多格开始，变化还不太明显。','相邻两格合一，接着往下减。','这时候，开始听得出差别了。','再减一半，听听人声有什么变化。','每格一样宽，唱腔开始糊了。','低频分细一点，高频可以合宽一点。']
CREDIT='双爪敲键的灵感：Bongo Cat（StrayRogue / DitzyFlama）'
def config():
    p=argparse.ArgumentParser()
    p.add_argument('--config',type=Path,required=True,help='Local JSON: song, tap_audio, flat_video, tap_video, subtitles (optional), stages, video_offset, cats_at.')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--font',default='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    p.add_argument('--font-index',type=int,default=2)
    p.add_argument('--fps',type=int,default=24)
    p.add_argument('--iterations',type=int,default=66)
    p.add_argument('--mix-cache',type=Path)
    p.add_argument('--end',type=float,help='Short QA render.')
    return p.parse_args()
def run(c):return sp.check_output([str(x) for x in c])
def stream(c):return sp.Popen([str(x) for x in c],stdout=sp.PIPE,stderr=sp.DEVNULL)
def box(d,b,fill=PANEL,outline=LINE,r=15):d.rounded_rectangle(tuple(map(round,b)),r,fill=fill,outline=outline,width=1)
def col(a,b,s):return tuple(int(x+(y-x)*max(0,min(1,s))) for x,y in zip(a,b))
def smooth(p):p=float(np.clip(p,0,1));return p*p*(3-2*p)
def lerp(a,b,q):return tuple(a1+(b1-a1)*q for a1,b1 in zip(a,b))
def paste_fit(out,im,b):
    x,y,w,h=tuple(map(round,b)); im=im.resize((w,h),RESAMPLE);out.paste(im,(x,y))
def tc(t):
    h,m,s=re.split('[:]',t);return int(h)*3600+int(m)*60+float(s.replace(',','.'))
def subs(p):
    if not p:return []
    ss=Path(p).read_text(encoding='utf-8-sig')
    xs=[]
    for block in re.split(r'\n\s*\n',ss.strip()):
        ls=block.splitlines()
        for i,l in enumerate(ls):
            m=re.match(r'(\d+:\d+:\d+[,\.]\d+)\s*-->\s*(\d+:\d+:\d+[,\.]\d+)',l)
            if m:xs.append((tc(m[1]),tc(m[2]),[re.sub('<[^>]+>','',u) for u in ls[i+1:] if u.strip()]));break
    return sorted(xs)
def geometry():
    # Spiral enters from the source bar and resolves to one clockwise low-to-high ring.
    result=[]
    m=np.log1p(np.diff(BANDS).reshape(32,2).sum(axis=1))
    for j in range(32):
        theta=math.radians(-82+j*360/32)
        cx=983+224*math.cos(theta); cy=380+215*math.sin(theta)
        sz=30+18*(m[j]-min(m))/(max(m)-min(m))
        ww=np.diff(BANDS)[2*j:2*j+2]/max(np.diff(BANDS))
        widths=tuple(5+11*np.sqrt(ww))
        result.append((cx,cy,sz,widths))
    return result
def main():
    a=config(); cfg=json.loads(a.config.read_text()); stages=cfg['stages'];fps=a.fps
    if [m for _,m in stages]!=MODES or stages[0][0]!=0 or sorted(set(t for t,_ in stages))!=[t for t,_ in stages]:raise ValueError('Expected seven ordered stages starting at t=0.')
    reference=decode(cfg['song'],2)
    dur=min(len(reference)/FS,a.end) if a.end else len(reference)/FS
    reference=reference[:round(dur*FS)]
    hits,bank=analyze_taps(decode(cfg['tap_audio'])[:,0])
    stages=[s for s in stages if s[0]<dur]
    if a.mix_cache and a.mix_cache.exists():
        z=np.load(a.mix_cache); mix=z['mix'];trace=z['trace']
        if len(mix)!=len(reference):raise ValueError('Mix cache duration mismatch.')
    else:
        mix,trace=make_mix(reference,bank,stages,a.iterations)
        if a.mix_cache:np.savez(a.mix_cache,mix=mix,trace=trace)
    if cfg.get('audio_only'):return
    out=a.out; out.parent.mkdir(parents=True,exist_ok=True)
    seconds=dur+3.5; total=round(seconds*fps); n=round(dur*fps)
    mixed=np.pad(mix,((0,round((total/fps-dur)*FS)),(0,0)))
    tail=min(len(mix),round(.27*FS))
    mixed[len(mix)-tail:len(mix)]*=np.linspace(1,0,tail)[:,None]
    scratch=out.with_suffix('.work.wav')
    wavfile.write(scratch,FS,np.clip(mixed*32767,-32768,32767).astype('i2'))
    taps0=run(['ffmpeg','-v','error','-threads','2','-i',cfg['tap_video'],'-map','0:v:0','-vf','fps=25,scale=162:288','-f','rawvideo','-pix_fmt','rgb24','-'])
    tap_frames=np.frombuffer(taps0,dtype='u1').reshape(-1,288,162,3)
    video=stream(['ffmpeg','-v','error','-threads','2','-ss',cfg.get('video_offset',0),'-i',cfg['flat_video'],'-map','0:v:0','-t',dur,'-vf',f'fps={fps},scale=688:386:flags=bicubic','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-'])
    fonts={i:ImageFont.truetype(a.font,i,index=a.font_index) for i in (12,13,14,15,16,17,18,20,22,24,26,29,30,33,36,43,60)}
    def tx(d,x,y,text,s,c=PAPER,anchor='la'):d.text((x,y),text,fill=c,font=fonts[s],anchor=anchor)
    caps=subs(cfg.get('subtitles')); ge=geometry()
    Y,X=np.mgrid[0:H,0:W]
    grd=np.exp(-((X-405)/730)**2-((Y-280)/500)**2)
    bg=Image.fromarray(np.uint8(np.array(BG)[None,None,:]+grd[...,None]*np.array([10,13,9])[None,None,:]))
    cats={(j,l,r):paint_cat(j,bool(l),bool(r)).convert('RGBA').resize((round(sz),round(sz*108/112)),RESAMPLE) for j,(cx,cy,sz,ww) in enumerate(ge) for l in (0,1) for r in (0,1)}
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',str(scratch),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(out)],stdin=sp.PIPE)
    win=np.hanning(FFT); mics=np.pad(mix.mean(axis=1),(FFT//2,FFT)); energy=[]
    for i in range(n):
        j=round(i*FS/fps); energy.append(np.abs(np.fft.rfft(mics[j:j+FFT]*win))[1:])
    energy=np.asarray(energy)
    bands={}
    for mode in MODES[1:]:
        en=bin_levels(energy.T,band_edges(mode)).T
        lo,hi=np.percentile(en,[35,97],axis=0)
        bands[mode]=np.clip((en-lo)/(hi-lo+.015),0,1)
    hold=np.zeros(64); playing=np.zeros(64,dtype=bool); hit_at=-10; sel=0; subidx=0; k=0
    frame_len=688*386*3; fallback=None; clips=[]
    marks=set(round(t*fps) for t in [1,12.5,26.3,cfg['cats_at']+.7,cfg['cats_at']+3.2,dur-3,dur+1])
    # Synthesized bands are deterministic; clip selection follows the exact tap-ID trace.
    audit={'frames':total,'cats':32,'checks':[0]*64,'stage_frames':[], 'layout':'64 independent animated keys, two per cat'}
    try:
        for i in range(total):
            t=i/fps; im=bg.copy(); d=ImageDraw.Draw(im)
            if i>=n:
                d.ellipse((488,122,790,424),fill=(30,61,55),outline=(78,119,100),width=2)
                for j,(cx,cy,sz,w) in enumerate(ge):
                    xc=640+(cx-983)*.5;yc=275+(cy-380)*.5
                    im.paste(cats[j,0,0],(round(xc-sz/2),round(yc-18)),cats[j,0,0])
                tx(d,638,267,'谢谢收听',43,GOLD,'mm')
                tx(d,640,469,CREDIT,22,PAPER,'mm')
                tx(d,640,522,'猫咪形象为本片原创，未使用原图',18,MUTED,'mm')
                tx(d,640,562,'代码：C. Geesaurus · MV Production',17,MUTED,'mm')
            else:
                raw=video.stdout.read(frame_len)
                if len(raw)==frame_len:fallback=Image.frombytes('RGB',(688,386),raw)
                if fallback is None: raise ValueError('No usable frame in supplied flat video.')
                while k+1<len(stages) and stages[k+1][0]<=t:
                    k+=1;audit['stage_frames'].append([i,stages[k][1]])
                method=stages[k][1]
                cat_t=t-cfg['cats_at']; swap=smooth(cat_t/1.5); appear=smooth((cat_t-1.5)/.6)
                tx(d,30,18,'用一个缓降器，唱完一首歌',33)
                tx(d,31,63,'声音实验  /  DIFFERENT WAYS TO RESAMPLE A SONG',13,MUTED)
                tx(d,1246,25,f'{int(t)//60:02}:{int(t)%60:02}',22,GOLD,'ra')
                for j,(name,lab) in enumerate(zip(MODES,MODE_TITLE)):
                    x=516+j*103
                    box(d,(x,53,x+97,79),(52,82,68) if j==k else (24,43,42),LINE,9)
                    tx(d,x+48,66,lab,13,GOLD if j==k else MUTED,'mm')
                box(d,(22,91,723,493),r=15); im.paste(fallback,(29,99))
                tx(d,43,111,'ALPHA  /  平面版',14,PAPER)
                while subidx<len(caps) and t>caps[subidx][1]+cfg.get('subtitle_offset',0):subidx+=1
                if subidx<len(caps):
                    ta,tb,lines=caps[subidx]
                    if ta+cfg.get('subtitle_offset',0)<=t<=tb+cfg.get('subtitle_offset',0):
                        lines=lines[:2];box(d,(57,413,696,474),(15,26,24),(31,50,45),9)
                        for j,line in enumerate(lines):
                            size=(18 if len(line)>29 else 22) if not j else (15 if len(line)>36 else 17)
                            tx(d,376,429+j*25,line,size,PAPER if not j else (199,215,201),'mm')
                values=bands[method][i] if method!='original' else np.array([])
                hvals=bands['64u'][i]
                hold=np.maximum(hvals,hold*.77)
                # Hysteresis keeps physically distinct strikes from strobing across adjacent frames.
                press=np.where(playing,hold>.51,hold>.78)
                if cat_t>1.5:
                    for j in np.flatnonzero(press & ~playing):audit['checks'][j]+=1
                playing=press
                if swap<.999:
                    box(d,(22,507,723,684),fill=(24,44,42))
                    tx(d,40,516,'频段面板',20)
                    tx(d,694,522,'低频  →  高频',15,MUTED,'ra')
                    if method=='original':
                        tx(d,370,605,'原曲对照 · 还没有把声音压成格子',22,MUTED,'mm')
                    elif method!='64u':
                        cols={'1024':64,'512':64,'256':32,'128':32,'64':16}[method]; rows=len(values)//cols
                        dx=659/cols;dy=121/rows
                        for j,v in enumerate(values):
                            x=41+j%cols*dx;y=547+j//cols*dy
                            d.rounded_rectangle((x,y,x+dx-2,y+dy-2),min(4,round(dy/4)),fill=col((42,69,60),TEAL,v))
                    elif cat_t<=0:
                        tx(d,40,546,'全频 · 0–12 kHz',13,MUTED)
                        tx(d,40,605,'低频放大 · 0–1.5 kHz',13,MUTED)
                        for limit,y in [(1024,570),(128,630)]:
                            for j,v in enumerate(hold):
                                if BANDS[j]>=limit:break
                                x1=42+657*BANDS[j]/limit;x2=42+657*min(limit,BANDS[j+1])/limit
                                d.rectangle((x1,y,max(x1,x2-1),y+26),fill=col((42,69,60),TEAL,v))
                b=lerp((738,91,1248,468),(22,507,270,684),swap)
                box(d,b);x1,y1,x2,y2=b
                tx(d,x1+15,y1+10,'采样近景',16)
                idx=trace[min(len(trace)-1,round(t*FS/HOP))]
                if t-hit_at>.48 or hit_at<0:
                    if idx>=0:sel=int(idx)
                    hit_at=t
                fidx=int(np.clip(round((hits[sel]-.13+min(.48,t-hit_at))*25),0,len(tap_frames)-1))
                img=Image.fromarray(tap_frames[fidx]);hh=(y2-y1)-42; ww=hh*162/288
                paste_fit(im,img,((x1+x2-ww)/2,y1+33,ww,hh))
                if x2-x1>210:tx(d,x2-14,y1+14,f'{sel+1:02}/{len(hits):02}' if idx>=0 else '素材',13,MUTED,'ra')
                b2=lerp((738,482,1248,684),(286,507,723,684),swap)
                box(d,b2); x1,y1,x2,y2=b2
                tx(d,x1+18,y1+11,'当前音轨',15,MUTED)
                tx(d,x1+18,y1+37,MODE_TITLE[k],36,GOLD)
                tx(d,x1+18,y1+94,('可以让 32 只猫来演奏。' if swap>.18 else MODE_NOTE[k]),20)
                tx(d,x1+18,y1+139,'原曲片段' if not k else '真实敲击参与重合成 · 不叠原唱',15,MUTED)
                if swap>0:
                    # During travel the same keys stay live. Their widths are scaled for legibility on the stage.
                    for j,(cx,cy,sz,ww) in enumerate(ge):
                        cat=cats[j,int(playing[2*j]),int(playing[2*j+1])]
                        if appear>0:
                            pic=cat if appear>=.999 else cat.copy()
                            if appear<.999:pic.putalpha(pic.getchannel('A').point(lambda val:round(val*appear)))
                            im.paste(pic,(round(cx-sz/2),round(cy-sz*.56)),pic)
                        for lr in (0,1):
                            bi=j*2+lr
                            origin=(42+657*(BANDS[bi]+BANDS[bi+1])/2048,583)
                            dist=(-1 if not lr else 1)*sz*(18/112)
                            xx,yy=lerp(origin,(cx+dist,cy+sz*.29),swap)
                            yy-=math.sin(swap*math.pi)*(18+10*(j%3))
                            hw=(1-swap)*max(1,657*(BANDS[bi+1]-BANDS[bi])/2048)+swap*ww[lr]/2
                            lit=bool(playing[bi]) if appear>0 else False
                            v=hold[bi];cc=col((53,85,75),TEAL,v)
                            d.rounded_rectangle((xx-hw,yy-4,xx+hw,yy+4),3,fill=GOLD if lit else cc,outline=(117,135,91) if lit else LINE)
                    if appear>.2:
                        mid=col(BG,PAPER,appear)
                        # A tiny bowl of douhua, visible without competing with the cats.
                        d.ellipse((937,329,1029,355),fill=(208,224,194),outline=(239,235,206),width=2)
                        d.pieslice((936,332,1030,406),0,180,fill=(88,133,119),outline=(159,196,173),width=2)
                        d.ellipse((949,333,1019,351),fill=(248,235,188))
                        for ox,oy in ((0,0),(13,2),(-12,3),(24,-1),(-26,-3)):
                            d.ellipse((982+ox,340+oy,986+ox,344+oy),fill=(174,128,78))
                        tx(d,983,419,'32 只猫 × 2 只爪',29,mid,'mm')
                        tx(d,983,451,'一只爪管一格，亮了就按',15,col(BG,MUTED,appear),'mm')
                d.rectangle((28,704,1251,706),fill=(32,55,51))
                d.rectangle((28,703,28+1223*t/dur,707),fill=TEAL)
            p.stdin.write(im.tobytes())
            if i in marks:clips.append(im.resize((512,288),RESAMPLE))
            if i%(24*fps)==0:print('frame',i,'/',total,flush=True)
    finally:
        p.stdin.close(); video.stdout.close(); video.wait(); result=p.wait()
    if result:raise RuntimeError('Encoding failed.')
    scratch.unlink()
    audit['subtitle_entries']=len(caps)
    out.with_suffix('.checks.json').write_text(json.dumps(audit,indent=2))
    if clips:
        sheet=Image.new('RGB',(512*2,288*math.ceil(len(clips)/2)))
        for j,img in enumerate(clips):sheet.paste(img,(512*(j%2),288*(j//2)))
        sheet.save(out.with_suffix('.qa.jpg'),quality=88)
if __name__=='__main__': main()

