"""Cartclue renderer for the ChatGPT + Sound production workflow."""
import argparse,json,math,random,subprocess,sys,shutil
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,features
from studio import new,export
from mix import graph
from media_check import inspect

def run(cmd):
    subprocess.run(cmd,check=True)

def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))

@lru_cache(None)
def font(px,hindi=False):
    face='Noto Sans Devanagari:style=Bold' if hindi else 'DejaVu Sans:style=Bold'
    path=subprocess.check_output(['fc-match','-f','%{file}',face],text=True)
    if hindi and ('Devanagari' not in path or not features.check('raqm')):
        raise ValueError('Install Noto Sans Devanagari and Pillow with RAQM')
    return ImageFont.truetype(path,px)

def label(d,text,x,y,width,px,fill,maxlines=2):
    for size in range(int(px),8,-1):
        f=font(size,any('ऀ'<=c<='ॿ' for c in text))
        lines=['']
        for word in text.split():
            trial=(lines[-1]+' '+word).strip()
            if f.getlength(trial)>width: lines.append(word)
            else: lines[-1]=trial
        if len(lines)<=maxlines and all(f.getlength(l)<=width for l in lines):
            d.multiline_text((x,y),'\n'.join(lines),font=f,fill=fill,spacing=int(.21*size),anchor='mm',align='center')
            return
    raise ValueError('Shorten display line: '+text)

def stamp(seconds):
    minutes,ms=divmod(round(seconds*1000),60000)
    return '%02d:%02d:%02d,%03d'%(minutes//60,minutes%60,ms//1000,ms%1000)

def frames(scene,index,total,w,h,n,fps):
    u=min(w,h)
    rng=random.Random(index+31)
    stars=[(rng.random(),rng.random(),rng.random()) for _ in range(90)]
    base=Image.linear_gradient('L').resize((w,h))
    base=Image.composite(Image.new('RGB',(w,h),'#07111f'),Image.new('RGB',(w,h),'#193846'),base)
    a=scene.get('accent','#ffbf69')
    motif=scene['visual']
    for i in range(n):
        t=i/(n-1)
        k=1-(1-min(1,i/(fps*.55)))**3
        im=base.copy()
        d=ImageDraw.Draw(im)
        cx=w*.5
        cy=h*.38
        r=.205*u
        for x,y,v in stars:
            px=(x*w+(t+index)*v*u*.08)%w
            d.ellipse((px,y*h,px+1+v, y*h+1+v),fill='#4b7283')
        if motif=='city':
            d.ellipse((cx-r*.4,cy-r,cx+r*.4,cy-r*.2),fill=a)
            for layer,color in enumerate(['#285061','#142f40','#091b2b']):
                for j in range(29):
                    x=w*((j-2)/24-t*.024*(layer+1))
                    height=u*(.06+.19*stars[j+layer*29][1]-.026*layer)
                    bottom=cy+.15*u
                    d.rectangle((x,bottom-height,x+w/25,bottom),fill=color)
                    for z in range(int(height/(u*.024))):
                        if (j+z*7+layer)%4==0:
                            d.rectangle((x+.008*w,bottom-height+z*.024*u,x+.012*w,bottom-height+z*.024*u+.005*u),fill=a)
        elif motif=='signal':
            for j in range(75):
                x=cx+(j-37)*u*.009
                v=abs(math.sin(j*.4-t*10)*math.cos(j*.13+t*3))
                height=u*(.006+.15*v*math.exp(-((j-37)/26)**2))*k
                d.line((x,cy-height,x,cy+height),fill=a if j<75*t else '#78b0c1',width=max(2,int(u*.005)))
        elif motif=='steps':
            for j,word in enumerate(scene['items']):
                yy=cy+(j-1)*u*.119
                active=t*3>=j
                d.rounded_rectangle((cx-u*.415,yy-.05*u,cx+u*.415,yy+.05*u),radius=.02*u,fill=a if active else '#26485a')
                label(d,word,cx,yy,.75*u,.04*u,'#07111f' if active else 'white',1)
        elif motif=='orbit':
            for j in range(3):
                q=r*(.55+j*.3)*(.7+.3*k)
                d.ellipse((cx-q,cy-q,cx+q,cy+q),outline='#487588',width=2)
                angle=t*(j+1)*1.7+j*2
                x,y=cx+q*math.cos(angle),cy+q*math.sin(angle)
                d.ellipse((x-.018*u,y-.018*u,x+.018*u,y+.018*u),fill=a)
            label(d,scene.get('focus',''),cx,cy,r,.07*u,'white',1)
        else:
            raise ValueError('Unsupported visual '+motif)
        label(d,'%02d   /   %02d'%(index+1,total),cx,h*.094,w*.8,u*.028,a,1)
        label(d,scene['title'],cx,h*.66+(1-k)*u*.06,w*.84,u*.081,'white')
        label(d,scene['line'],cx,h*.84,w*.84,u*.037,'#d0e4ed',3)
        d.rectangle((0,h-u*.006,w*(index+t)/total,h),fill=a)
        yield im.tobytes()

def render(spec,out):
    job=json.loads(spec.read_text())
    root=spec.resolve().parent
    scenes=job['scenes']
    fps=job.get('fps',30)
    if not scenes or fps not in [24,25,30,50,60]: raise ValueError('Check scenes and integer fps')
    plan=new(job['profile'],1,job.get('format'),fps)
    w,h=plan['size']
    if w%2 or h%2 or min(w,h)<360: raise ValueError('Use even dimensions >=360')
    plan['shots']=[]
    pos=0
    subs=[]
    def add(key,bus,src,start,end,db):
        file=(root/src).resolve(strict=True)
        plan['cues'].append(dict(id=key,bus=bus,start=start,end=end,gain_db=db,source=str(file.relative_to(root)),rights=job.get('rights','owned'),note='Authorized production input'))
    if job.get('cleared') is not True: raise ValueError('Check rights before mixing')
    for j,s in enumerate(scenes,1):
        if s['visual']=='steps' and len(s['items'])!=3: raise ValueError('Supply three steps')
        if not s['line'].strip() or not s['title'].strip(): raise ValueError('Missing copy')
        start=pos+round(.16*fps)
        end=start+math.ceil(duration(root/s['voice'])*fps)
        stop=end+round(.33*fps)
        plan['shots'].append(dict(id='s%d'%j,start=pos,end=stop,action=s['title']))
        add('v%d'%j,'VO',s['voice'],start,end,s.get('voice_db',0))
        if s.get('fx'): add('f%d'%j,'FX',s['fx'],pos,stop,s.get('fx_db',-13))
        subs.append(f"{j}\n{stamp(start/fps)} --> {stamp(end/fps)}\n{s['line']}\n")
        pos=stop
    plan['frames']=pos
    if job.get('bed'): add('room','AMB',job['bed'],0,pos,job.get('bed_db',-17))
    out.mkdir(parents=True,exist_ok=False)
    export(plan,out/'edit')
    (out/'plan.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False))
    (out/'storyboard.json').write_text(json.dumps(job,indent=2,ensure_ascii=False))
    (out/'captions.srt').write_text('\n'.join(subs))
    run(graph(plan,root,out/'premix.wav'))
    target=float(plan['target_lufs'] or -16)
    cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0','-i',str(out/'premix.wav'),'-af',f'loudnorm=I={target}:TP=-2:LRA=10,aresample=48000,apad,atrim=end_sample={round(pos*48000/fps)},asetpts=N/SR/TB','-ar','48000','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'final.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i,(scene,shot) in enumerate(zip(scenes,plan['shots'])):
            for data in frames(scene,i,len(scenes),w,h,shot['end']-shot['start'],fps):
                proc.stdin.write(data)
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('Encoding failed')
    report=inspect(out/'final.mp4',plan)
    (out/'qc.json').write_text(json.dumps(report,indent=2))
    print(report)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('spec',type=Path)
    parser.add_argument('output',type=Path)
    a=parser.parse_args()
    render(a.spec,a.output)
