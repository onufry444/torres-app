"""Download selected Windows UCI programs from their upstream releases."""
from pathlib import Path
import tempfile
import shutil
import zipfile
import urllib.request
import library2 as lib

# Name, upstream release, filename, pinned SHA-256, executable inside ZIP
PACKAGES = [
    ('Stockfish 19 Native','official-stockfish/Stockfish/releases/download/sf_19','stockfish-windows-x86-64-universal.zip','3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7','stockfish-windows-x86-64-universal.exe'),
    ('Leela Chess Zero 0.32.1','LeelaChessZero/lc0/releases/download/v0.32.1','lc0-v0.32.1-windows-onnx-dml.zip','86aac242b3a1c6986d02acc33b8cc64175b11a21b6941c62443c07fa18ac7539','lc0.exe'),
    ('Berserk 14','jhonnold/berserk/releases/download/14','berserk-14-avx2.exe','129df854a536d72143d431d1b764ddbd7e50e2f54c28e6ac9ffb50d7a85d6462',None),
    ('Caissa 2.0','Witek902/Caissa/releases/download/2.0','caissa-2.0-x64-avx2.exe','043c0925df8c608d0d87b9e6b1c761240ddd1901ee8cba49e346686b28816b97',None),
    ('Obsidian 16','gab8192/Obsidian/releases/download/v16.0','Obsidian160-avx2.exe','00f9f5566e815275e29fec85f1e4d1dff0b8301ceb23f6bb79de68dcdce98743',None),
    ('PlentyChess 8','Yoshie2000/PlentyChess/releases/download/b-v8.0.0','PlentyChess-8.0.0-windows-avx2.exe','64a3b305da9c17eab8d628f699d41149e0013ffd6d4cc10cceb5808d98a292e2',None),
    ('Reckless 0.9.0','codedeliveryservice/Reckless/releases/download/v0.9.0','reckless-windows-avx2.exe','b74ead5648cfa7a7a9f51d04566cf00f56dcf90dacd1252990906223bf1891b8',None),
    ('RubiChess 20240817','Matthies/RubiChess/releases/download/20240817','RubiChess-20240817.zip','03f613173cdd34998d8a01e972d8348791d11369c1506e96cc33467a1666bf86','RubiChess-20240817_x86-64-avx2.exe'),
]

def install(package):
    name,source,filename,sha,exe=package
    dest=lib.ROOT/'engines'
    dest.mkdir(exist_ok=True)
    url='https://github.com/'+source+'/'+filename
    print('Downloading',url,flush=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        tmp=Path(tmp)
        payload=tmp/filename
        with urllib.request.urlopen(url,timeout=90) as response, payload.open('wb') as out:
            shutil.copyfileobj(response,out)
        if lib.digest(payload)!=sha:
            raise ValueError('File does not match the expected SHA-256')
        stage=tmp/'package'
        stage.mkdir()
        if exe:
            with zipfile.ZipFile(payload) as z:
                for item in z.infolist():
                    leaf=Path(item.filename).name
                    if item.is_dir() or not (leaf==exe or leaf.endswith(('.nnue','.dll','.pb.gz','.txt')) or 'LICENSE' in leaf or leaf=='COPYING'):
                        continue
                    with z.open(item) as src,(stage/leaf).open('wb') as out:
                        shutil.copyfileobj(src,out)
        else:
            payload.rename(stage/filename)
        key=lib.digest(stage/(exe or filename))
        existing=lib.library.get(key)
        if existing and Path(existing['path']).is_file() and lib.digest(Path(existing['path']))==key:
            print(name,'is already installed.')
            return
        target=dest/(name.replace(' ','-')+'-'+tmp.name)
        stage.rename(target)
    key,entry=lib.probe(target/(exe or filename))
    entry['name']=name
    lib.library[key]=entry
    lib.save()
    print('Added',name)

def main():
    print('Close Torres and its server first. Choose only programs you trust.')
    print('Selected engines will be downloaded and run to read their settings.')
    for i,(name,source,*_) in enumerate(PACKAGES,1):
        print(i,name,'-',source.split('/releases/')[0])
    choice=input('Enter numbers separated by spaces, ALL, or press Enter to cancel: ').strip()
    if not choice:return
    selected=list(range(1,len(PACKAGES)+1)) if choice.upper()=='ALL' else choice.split()
    if any(str(i) not in map(str,range(1,len(PACKAGES)+1)) for i in selected):
        print('Invalid selection. No changes made.')
        return
    for i in dict.fromkeys(selected):
        try:install(PACKAGES[int(i)-1])
        except Exception as e:print('Could not install',PACKAGES[int(i)-1][0],e)
    print('Start Play Torres 2.bat to see installed engines.')

if __name__=='__main__':main()
