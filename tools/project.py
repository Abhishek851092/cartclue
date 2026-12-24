"""Local project journal, clean staging and verification. No rendering or network calls."""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def inventory():
    return {p.as_posix():[p.stat().st_size,digest(p)] for name in ['private','references','source','production','archive'] for p in sorted(Path(name).rglob('*')) if p.is_file() and '__pycache__' not in p.parts}

def verify(full):
    saved=json.loads(Path('checks/files.json').read_text())
    if full and not Path('private').exists():sys.exit('Full archive required')
    required={k:v for k,v in saved.items() if full or not k.startswith('private/')}
    actual=inventory()
    errors=[k for k,v in required.items() if actual.get(k)!=v]
    errors.extend(k for k in actual if k not in saved and (full or not k.startswith('private/')))
    for p in [*Path('tests').glob('*.py'),*Path('tools').glob('*.py'),*Path('source').rglob('*.py'),*Path('production').rglob('*.py')]:
        compile(p.read_bytes(),str(p),'exec')
    for p in [*Path('studio').rglob('*.md'),Path('README.md'),Path('AGENTS.md'),*Path('docs').glob('*.md'),*Path('skills').rglob('*.md')]:
        for s in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if not s.startswith(('https:','http:','#')) and not (p.parent/s.split('#')[0]).exists():errors.append(f'{p} -> {s}')
    if full:
        scenes=json.loads(Path('checks/scenes.json').read_text())
        if len(scenes)!=len(list(Path('private/scenes').glob('*.blend'))) or any(s['unpacked'] for s in scenes):errors.append('Blender report')
        for p in Path('private/film').rglob('*.gltf'):
            doc=json.loads(p.read_text())
            for ref in doc.get('buffers',[])+doc.get('images',[]):
                u=ref.get('uri','')
                if u and not u.startswith('data:') and not (p.parent/u).exists():errors.append(u)
        for p,fn in [('Last-Human-on-Earth-60s.mp4',1440),('Last-Human-3D-V6.mp4',360)]:
            file=Path('private/masters')/p
            data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
            streams={s['codec_type']:s for s in data['streams']}
            if int(streams['video']['nb_frames'])!=fn or any(abs(float(streams[k]['duration'])-fn/24)>.01 for k in ['video','audio']):errors.append(p)
    if errors:sys.exit('Review changes or missing files before indexing:\n'+'\n'.join(errors))
    print('PASS',len(required),'files with matching SHA-256. Source parsing and local document links OK.')

def stage(target):
    dest=Path("work")/("feature" if target=="film" else target)
    if dest.exists():sys.exit(f'{dest} already exists. Rename the earlier work folder to keep it.')
    if not Path('private/film/head.glb').exists():sys.exit('Staging requires the full private archive.')
    if target=='film':
        stream=dest/'film'
        shutil.copytree('production',dest)
        shutil.copytree('private/film',stream,dirs_exist_ok=True)
        shutil.copy2('private/sound.wav',dest)
    else:
        shutil.copytree('source/'+target,dest)
        for x in ('src.npz','iris_bump.png','iris_color.png','rough.npy','data9.npz','film/face.jpg','film/normal.jpg','film/head.glb'):
            shutil.copy2(Path('private')/x,dest)
    print('Ready in',dest.resolve())

def record(a):
    if not re.fullmatch('[a-z0-9][a-z0-9-]{1,63}',a.slug):sys.exit('Use a short lowercase slug with hyphens.')
    now=datetime.datetime.now(datetime.timezone.utc)
    name=now.strftime('%Y%m%dT%H%M%S%fZ')+'-'+a.slug+'.md'
    folder=Path('log');folder.mkdir(exist_ok=True)
    def val(x):
        return x.strip() or sys.exit('Empty journal field')
    p=folder/name
    with p.open('x') as file:
        print('# '+a.slug+'\n\n'+now.isoformat(),'·',a.status,file=file)
        for k in ('request','change','evidence','problem','next'):
            print('\n## '+k.title()+'\n\n'+val(getattr(a,k)),file=file)
    print(p)
if __name__=='__main__':
    cli=argparse.ArgumentParser();sub=cli.add_subparsers(dest='cmd',required=True)
    sub.add_parser('verify').add_argument('--full',action='store_true')
    sub.add_parser('index')
    sub.add_parser('stage').add_argument('target',choices=['v7','v8','v9','v10','v11','film'])
    r=sub.add_parser('record');r.add_argument('slug');r.add_argument('--status',required=True,choices=['tested','failed','proposed','paused','approved','delivered'])
    for k in ('request','change','evidence','problem','next'):r.add_argument('--'+k,required=True)
    a=cli.parse_args()
    if a.cmd=='stage':stage(a.target)
    elif a.cmd=='verify':verify(a.full)
    elif a.cmd=='record':record(a)
    elif a.cmd=='index':
        if not Path('private/film/city.hdr').is_file():sys.exit('Refresh the index from a full copy only.')
        Path('checks/files.json').write_text(json.dumps(inventory(),indent=1)+'\n')
