"""Linux fixture. Optional argument is a directory containing 0install."""
import functools, hashlib, http.server, os, pathlib, shutil, subprocess, sys
import tempfile, threading, time, urllib.request

Path = pathlib.Path
here = Path(__file__).resolve().parent
zero = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
base = ['bwrap','--unshare-all','--die-with-parent','--clearenv',
        '--ro-bind','/usr','/usr','--symlink','usr/lib','/lib',
        '--symlink','usr/lib','/lib64','--symlink','usr/bin','/bin',
        '--symlink','/work/var','/var','--proc','/proc','--dev','/dev','--tmpfs','/tmp',
        '--setenv','PATH','/usr/bin','--setenv','HOME','/work']
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def command(name, argv, cwd, want=0):
    t = time.monotonic()
    r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=30)
    note = (r.stdout+r.stderr).strip().replace(str(root),'TEMP').replace('\n',' / ')
    print(name, r.returncode, round(1000*(time.monotonic()-t),2), note)
    if r.returncode != want:
        raise RuntimeError(name)
    return r.stdout.strip()

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def receive(src, method, route, pin):
    dst = root/(method+route)
    dst.mkdir()
    (dst/'var').mkdir()
    t = time.monotonic()
    for f in sorted(src.iterdir()):
        if route=='http':
            data = opener.open(url+f.name, timeout=3).read()
            (dst/f.name).write_bytes(data)
        else:
            shutil.copyfile(f,dst/f.name)
    print(route,method,'transfer 0', round(1000*(time.monotonic()-t),2),
          'bytes',sum(f.stat().st_size for f in dst.iterdir() if f.is_file()))
    box = base+['--bind',str(dst),'/work','--chdir','/work',
                '--ro-bind',str(root/'pub'),'/pub']
    if method=='zero':
        box += ['--ro-bind',str(zero),'/zero','--setenv','LD_LIBRARY_PATH','/zero',
                '--ro-bind',str(here/'zero.sh'),'/zero.sh']
    def run(name, script, want=0):
        return command(name,box+['bash','-euc',script],dst,want)
    if digest(dst/'SUMS')!=pin: raise RuntimeError('wrong selection')
    run('signature','openssl dgst -sha256 -verify /pub -signature sig SUMS')
    run('inventory','sha256sum -c SUMS',1 if route in ('omit','alter') else 0)
    if route in ('omit','alter'):
        if method=='zero' and route=='alter':
            # Independent tree-integrity control. No execution or import into a live cache.
            run('native-tree', 'echo changed > value; tar --mtime=@1700000000 -cf bad.tar value; /zero/0install store add "$(cat data.id)" ./bad.tar',1)
        return
    if method=='tar' and real:
        run('expected-set','sha256sum app.tar data.tar > received; cmp SUMS received; rm received')
    if method=='zero':
        action='bash /zero.sh import'
    else:
        action='tar xf app.tar; if test -f data.tar; then tar xf data.tar; fi; ./run'
    out=run('stage+launch',action)
    if out != ('v1 resource-A' if real else ''): raise RuntimeError(out)
    for name,h in hashes.items():
        hits=[p for p in dst.rglob(name) if p.is_file() and digest(p)==h]
        if len(hits)!=1: raise RuntimeError("payload mismatch")
    print('final logical bytes',sum(f.stat().st_size for f in dst.rglob('*') if f.is_file()))
    if real and method=='tar':
        (dst/'value').unlink()
        run('missing-at-launch','./run',7)
    # 0install stores read-only directories
    for d in dst.rglob('*'):
        if d.is_dir(): d.chmod(0o700)
    shutil.rmtree(dst)

opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for trial in range(1,4):
  for real in (False,True):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        print('trial',trial,'001' if real else '000')
        build=root/'build'
        build.mkdir()
        if not real:
            (build/'empty').touch()
            command('plain-copy',['cp','empty','copy'],build)
            if (build/'copy').stat().st_size: raise RuntimeError()
        code = r'''#include <stdio.h>
#include <stdlib.h>
int main(void){
 const char *p=getenv("RESOURCE");
 FILE *f=fopen(p?p:"value","r");
 char s[40];
 if(!f || !fgets(s,sizeof s,f)) return 7;
 printf("v1 %s",s);
 return 0;
}''' if real else 'int main(void){return 0;}'
        (build/'app.c').write_text(code)
        command('build',['gcc','app.c','-o','run'],build)
        parts={'app':'run'}
        if real:
            (build/'value').write_text('resource-A\n')
            parts['data']='value'
        hashes={f:digest(build/f) for f in parts.values()}
        print('payload',hashes,{f:(build/f).stat().st_size for f in hashes})
        for p,f in parts.items():
            command('pack',['tar','--mtime=@1700000000','--owner=0','--group=0',
                            '-cf',p+'.tar',f],build)
        command('key',['openssl','genpkey','-algorithm','EC','-pkeyopt',
                     'ec_paramgen_curve:P-256','-out','key'],root)
        command('public',['openssl','pkey','-in','key','-pubout','-out','pub'],root)
        pins={}
        for method in (['tar','zero'] if zero else ['tar']):
            src=root/method
            src.mkdir()
            if method=="zero": (src/"var").mkdir()
            for f in build.glob('*.tar'): shutil.copyfile(f,src/f.name)
            if method=='zero':
                command('select',base+['--bind',str(src),'/work','--chdir','/work',
                        '--ro-bind',str(zero),'/zero','--setenv','LD_LIBRARY_PATH','/zero',
                        '--ro-bind',str(here/'zero.sh'),'/zero.sh','bash','/zero.sh','select'],src)
                for f in list(src.iterdir()):
                    if f.is_dir():
                        for d in f.rglob('*'):
                            if d.is_dir(): d.chmod(0o700)
                        shutil.rmtree(f)
                    elif f.suffix not in ('.tar','.id') and f.name!='plan.xml': f.unlink()
                print('selected', (src/'plan.xml').read_text().replace('\n',' '))
            files=sorted(f.name for f in src.iterdir())
            (src/'SUMS').write_text(command('list',['sha256sum',*files],src)+'\n')
            pins[method]=digest(src/'SUMS')
            command('sign',['openssl','dgst','-sha256','-sign','../key','-out','sig','SUMS'],src)
            print(method,'objects',{f.name:f.stat().st_size for f in src.iterdir()})
            handler=functools.partial(Quiet,directory=str(src))
            with http.server.HTTPServer(('127.0.0.1',0),handler) as server:
                url='http://127.0.0.1:%d/'%server.server_port
                th=threading.Thread(target=server.serve_forever,args=(0.02,),daemon=True)
                th.start()
                try:
                    receive(src,method,'http',pins[method])
                    command('media',['cp','-r',method,method+'-usb'],root)
                finally:
                    server.shutdown()
                    th.join()
            shutil.rmtree(src)
        shutil.rmtree(build)
        (root/'key').unlink()
        for method,pin in pins.items():
            usb=root/(method+'-usb')
            receive(usb,method,'usb',pin)
            if real:
                missing=shutil.copytree(usb,root/(method+'-missing'))
                (missing/'data.tar').unlink()
                receive(missing,method,'omit',pin)
                with (usb/'data.tar').open('ab') as f: f.write(b'changed')
                receive(usb,method,'alter',pin)
