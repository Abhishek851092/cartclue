"""Frame-accurate planning, cue sheets and editable motion curves. Python 3.11+."""
import argparse, csv, json, math
from pathlib import Path
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
PROFILES = json.loads((ROOT/'studio/profiles.json').read_text())
SIZES = dict(wide=(1920,1080), vertical=(1080,1920), square=(1080,1080),
             portrait=(1080,1350), cinema=(3840,1608), uhd=(3840,2160))
EASE = dict(linear=lambda t:t, smooth=lambda t:t*t*(3-2*t),
            settle=lambda t:1-(1-t)**3, accelerate=lambda t:t**3,
            hold=lambda t:float(t==1))
BUSES = {'DX','VO','AMB','FOLEY','FX','MX','UI'}

def check(ok, message):
    if not ok:
        raise ValueError(message)

def numeric(x):
    return type(x) in (int,float) and math.isfinite(x)

def rate(value):
    fps = Fraction(str(value))
    check(0<fps<=1000, 'Invalid frame rate')
    return fps

def new(profile, seconds, fmt=None, fps=None):
    layout, default_rate, target, sound, motion = PROFILES[profile]
    fmt = fmt or layout
    size = SIZES.get(fmt) or tuple(map(int,fmt.split('x')))
    hz = rate(default_rate if fps is None else fps)
    n = round(Fraction(str(seconds))*hz)
    plan = dict(profile=profile, size=list(size), fps=str(hz), frames=n,
                audio=profile!='silent', target_lufs=target, max_dbtp=-1.5,
                sound_direction=sound, motion_direction=motion,
                shots=[dict(id='S01',start=0,end=n,action=motion)], cues=[], tracks=[])
    validate(plan)
    return plan

def validate(p):
    check(p['profile'] in PROFILES, 'Unknown profile')
    rate(p['fps'])
    n=p['frames']
    check(type(n)==int and n>0, 'Expected positive frame count')
    check(len(p['size'])==2 and all(type(v)==int and v>0 for v in p['size']), 'Bad size')
    check(type(p['audio'])==bool and (p['profile']!='silent' or not p['audio']), 'Bad audio flag')
    check(p['target_lufs'] is None or numeric(p['target_lufs']), 'Bad loudness target')
    check(numeric(p['max_dbtp']), 'Bad peak ceiling')
    ids=set()
    def register(row):
        key=row['id']
        check(isinstance(key,str) and key.strip() and key not in ids,'Empty or duplicate ID')
        ids.add(key)
    def span(row):
        register(row)
        a,b=row['start'],row['end']
        check(type(a)==type(b)==int and 0<=a<b<=n, 'Invalid span '+row['id'])
    cursor=0
    for s in p['shots']:
        span(s)
        check(s['start']==cursor and s['action'].strip(),'Gap, overlap or missing action')
        cursor=s['end']
    check(cursor==n,'Shots must cover the timeline')
    check(p['audio'] or not p['cues'],'Silent plan contains cues')
    for c in p['cues']:
        span(c)
        check(c['bus'] in BUSES and c['note'].strip(),'Unknown bus or missing cue text')
        check(numeric(c.get('gain_db',0)), 'Bad gain')
        offset=c.get('offset_ms',0)
        check(numeric(offset) and 0<=sample(p,c['start'],offset)<sample(p,c['end']), 'Offset outside timeline or cue')
    for t in p['tracks']:
        register(t)
        check(t['unit'].strip() and len(t['keys'])>=2,'Track needs units and two keys')
        prev=-1
        for frame,value,curve in t['keys']:
            check(type(frame)==int and prev<frame<n and numeric(value) and curve in EASE,'Invalid key in '+t['id'])
            prev=frame

def sample(p,frame,offset=0):
    return round(48000*frame/rate(p['fps'])+48*Fraction(str(offset)))

def values(keys):
    for (a,x,curve),(b,y,_) in zip(keys,keys[1:]):
        for f in range(a,b):
            yield f,x+(y-x)*EASE[curve]((f-a)/(b-a))
    yield keys[-1][0],keys[-1][1]

def export(p,folder):
    validate(p)
    folder.mkdir(parents=True,exist_ok=False)
    def write(name,headers,rows):
        with (folder/name).open('w',encoding='utf8',newline='') as stream:
            w=csv.writer(stream)
            w.writerow(headers)
            w.writerows(rows)
    write('shots.csv',['id','in_frame','out_exclusive','action'],
          ((s['id'],s['start'],s['end'],s['action']) for s in p['shots']))
    write('cues.csv',['id','bus','start_sample_48k','end_sample_48k','gain_db','source','rights','note'],
          ((c['id'],c['bus'],sample(p,c['start'],c.get('offset_ms',0)),sample(p,c['end']),
            c.get('gain_db',0),c.get('source',''),c.get('rights','unverified'),c['note'])
           for c in sorted(p['cues'],key=lambda c:sample(p,c['start'],c.get('offset_ms',0)))))
    write('motion.csv',['track','unit','frame','seconds','value'],
          ((t['id'],t['unit'],f,round(float(f/rate(p['fps'])),8),round(v,8))
           for t in p['tracks'] for f,v in values(t['keys'])))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='op',required=True)
    sub.add_parser('list')
    init=sub.add_parser('init')
    init.add_argument('profile',choices=PROFILES)
    init.add_argument('seconds')
    init.add_argument('output',type=Path)
    init.add_argument('--format')
    init.add_argument('--fps')
    for name in ('check','export'):
        cmd=sub.add_parser(name)
        cmd.add_argument('plan',type=Path)
        if name=='export':
            cmd.add_argument('folder',type=Path)
    args=parser.parse_args()
    try:
        if args.op=='list':
            for name,(layout,hz,_,sound,motion) in PROFILES.items():
                print(name,layout,hz,sound,motion,sep=' | ')
        elif args.op=='init':
            p=new(args.profile,args.seconds,args.format,args.fps)
            args.output.parent.mkdir(parents=True,exist_ok=True)
            with args.output.open('x') as out:
                json.dump(p,out,indent=2)
            print(args.output,p['frames'],'frames')
        else:
            p=json.loads(args.plan.read_text())
            validate(p)
            if args.op=='export':
                export(p,args.folder)
            print('OK',len(p['shots']),'shots',len(p['cues']),'cues',len(p['tracks']),'tracks')
    except (ValueError,KeyError,TypeError,AttributeError,ZeroDivisionError,OSError) as error:
        parser.error(str(error))
