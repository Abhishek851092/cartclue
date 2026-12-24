"""Create portable archives from a clean local repository. No network operations."""
from pathlib import Path
import subprocess as sp, tempfile,zipfile,os,json,sys
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def git(*args):return sp.check_output(['git',*args],text=True).strip()
if git('status','--porcelain'):sys.exit('Review and commit intended changes before packaging.')
if git('ls-files','private','work'):sys.exit('Unexpected tracked private files')
sp.run([sys.executable,'tools/project.py','verify','--full'],check=True)
rev=git('rev-parse','--short','HEAD')
dest=root/'dist'
dest.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    copy=Path(td)/'last-human-studio'
    sp.run(['git','clone','-q','--no-local',str(root),str(copy)],check=True)
    sp.run(['git','remote','remove','origin'],cwd=copy,check=True)
    for path in (copy/'.git'/'hooks').glob('*.sample'):path.unlink()
    sp.run(['git','fsck','--full'],cwd=copy,check=True)
    sp.run([sys.executable,'tools/project.py','verify'],cwd=copy,check=True)
    # Only copy verified inventory entries. Never recursively pack arbitrary private files.
    for edition in ['Source','Full']:
        archive=dest/f'Last-Human-{edition}-{rev}.zip'
        if archive.exists():sys.exit('Archive exists. Move it before rebuilding.')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
            for file in sorted(copy.rglob('*')):
                if file.is_file():z.write(file,file.relative_to(copy.parent))
            if edition=='Full':
                for key in json.loads(Path('checks/files.json').read_text()):
                    if key.startswith('private/'):
                        f=Path(key)
                        if f.is_symlink() or not f.resolve().is_relative_to(root/'private'):sys.exit('Unexpected source path')
                        z.write(f,copy.name+'/'+key)
        with zipfile.ZipFile(archive) as z:
            if z.testzip():sys.exit('ZIP checksum mismatch')
        print(archive.name,archive.stat().st_size,flush=True)
