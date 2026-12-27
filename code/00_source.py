"""Acquire once, then authenticate all seven CSVs and the data dictionary locally."""
from pathlib import Path
import hashlib, json, zipfile, urllib.request, shutil
from datetime import datetime, timezone
import platform,sqlite3,importlib.metadata as md
if not __debug__:raise RuntimeError("Enable Python assertions")
base=Path('private/source')
base.mkdir(parents=True,exist_ok=True)
Path('private/logs').mkdir(exist_ok=True)
url='https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip'
z=base/'uci349.zip'
expected='f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if not z.exists():
    with urllib.request.urlopen(url,timeout=120) as src,z.open('xb') as dst:shutil.copyfileobj(src,dst)
assert sha(z)==expected
z.chmod(0o444)
files={}
with zipfile.ZipFile(z) as f:
    names={n+'.csv' for n in 'assessments courses studentAssessment studentInfo studentRegistration studentVle vle'.split()}|{'OULAD.names'}
    assert set(f.namelist())==names and len(names)==len(f.infolist())
    for k in sorted(names):
        p=base/k
        if not p.exists():
            with f.open(k) as stream,p.open('xb') as out:shutil.copyfileobj(stream,out,1024**2)
        with f.open(k) as stream:h=hashlib.file_digest(stream,'sha256').hexdigest()
        assert sha(p)==h
        files[k]=dict(bytes=p.stat().st_size,sha256=h,zip_time=list(f.getinfo(k).date_time))
        p.chmod(0o444)
info=dict(dataset='OULAD',doi='10.24432/C5KK69',release='UCI 349, December 2015 deposit',url=url,
          archive_bytes=z.stat().st_size,archive_sha256=expected,members=files)
meta=Path('evidence/source.json')
if meta.exists():
    rec=json.loads(meta.read_text())
    assert info=={k:rec[k] for k in info}
else:
    info.update(acquired_utc=datetime.fromtimestamp(z.stat().st_mtime,timezone.utc).isoformat(),
          acquisition='HTTPS from UCI, curl, HTTP response dated 27 Dec 2026 01:45:39 GMT')
    meta.write_text(json.dumps(info,indent=2),encoding='utf8')
packages={s:md.version(s) for s in 'duckdb numpy scipy pandas scikit-learn xgboost matplotlib pillow psutil'.split()}
Path('private/versions.json').write_text(json.dumps(dict(python=platform.python_version(),packages=packages),indent=2))
print('Archive and',len(files),'members verified.',packages)
