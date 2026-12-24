"""Reassemble older exports in an ignored local directory. No re-encoding."""
import argparse, hashlib, json, os, subprocess, tempfile
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--parts', type=Path, help='earlier directory in extracted production-assets branch')
parser.add_argument('--ref', default='origin/production-assets')
args = parser.parse_args()
outputs = json.loads(Path('checks/exports.json').read_text())
masters = {Path(k).name for k in json.loads(Path('checks/files.json').read_text()) if k.startswith('private/masters/')}
dest = Path('work/earlier')
dest.mkdir(parents=True, exist_ok=True)
for name, (size, digest, *info) in outputs.items():
    if name in masters:
        continue
    if Path(name).name != name or not name.endswith('.mp4'):
        raise SystemExit('Unsafe file name')
    target = dest/name
    if os.path.lexists(target):
        with target.open('rb') as existing:
            if hashlib.file_digest(existing,'sha256').hexdigest()==digest:
                print('Already verified',name)
                continue
        raise SystemExit(f'Will not overwrite {target}')
    with tempfile.TemporaryDirectory(dir=dest) as td:
        tmp = Path(td)/name
        check = hashlib.sha256()
        with tmp.open('wb') as f:
            for i in range((size+4499999)//4500000):
                part = f'{name}.{i:03d}'
                if args.parts:
                    data = (args.parts/part).read_bytes()
                else:
                    data = subprocess.check_output(['git','show',f'{args.ref}:earlier/{part}'])
                check.update(data)
                f.write(data)
        if tmp.stat().st_size!=size or check.hexdigest()!=digest:
            raise SystemExit(f'Mismatch in {name}')
        os.link(tmp,target)
        print('Restored',target)
