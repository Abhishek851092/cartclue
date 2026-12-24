"""Restore only recorded, verified inputs. Existing work is never replaced."""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, os, subprocess, tempfile, zipfile
root = Path(__file__).resolve().parents[1]
os.chdir(root)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--parts', type=Path, help='folder containing assets.000 etc. after downloading production-assets')
parser.add_argument('--ref', default='origin/production-assets')
args = parser.parse_args()
inventory = json.loads(Path('checks/files.json').read_text())
expected = {k: v for k, v in inventory.items() if k.startswith('private/')}
parts = json.loads(Path('checks/volumes.json').read_text())
def require(test, message):
    if not test:
        raise SystemExit(message)
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
require(not os.path.lexists('private'), 'private/ exists. Use a fresh checkout to preserve your data.')
with tempfile.TemporaryDirectory(dir=root) as td:
    stage = Path(td)
    archive = stage / 'inputs.zip'
    with archive.open('wb') as out:
        for i, (length, sha) in enumerate(parts):
            name = f'assets.{i:03d}'
            if args.parts:
                data = (args.parts / name).read_bytes()
            else:
                data = subprocess.check_output(['git','show', f'{args.ref}:restore/{name}'])
            require(len(data)==length and hashlib.sha256(data).hexdigest()==sha, 'Bad volume '+name)
            out.write(data)
    with zipfile.ZipFile(archive) as z:
        require(len(z.namelist()) == len(expected) and set(z.namelist()) == set(expected), 'Unexpected archive entries')
        for member in z.infolist():
            key = member.filename
            name = PurePosixPath(key)
            require('..' not in name.parts and not name.is_absolute() and chr(92) not in key and ':' not in key, 'Unsafe path')
            size, sha = expected[key]
            require(member.file_size==size, 'Unexpected size '+key)
            path = Path(z.extract(member, stage))
            require(digest(path)==sha, 'Bad file '+key)
    require(not os.path.lexists('private'), 'Destination already exists')
    (stage/'private').rename('private')
print('Restored and checked', len(expected), 'files. Run python tools/project.py verify --full')
