"""Build LEP.exe, LEPShellExt.dll, LEPHelper_x86.exe and UAO-Test.exe with MSVC. Output: out/msvc/bin. Run setup.ps1 first."""
import re, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
G=Path(__file__).resolve().parents[2]; W=G/'out/msvc'  # repo root; everything generated goes under out/msvc
SDK=W/'sdk'; V='10.0.26100.0'
VC=Path((W/'vc.txt').read_text(encoding='utf-8-sig').strip())
RCEXE=Path((W/'kits.txt').read_text(encoding='utf-8-sig').strip())/'bin'/V/'x64/rc.exe'
OUT=W/'bin'; OUT.mkdir(parents=True,exist_ok=True)
INC=[f'/I{VC}\\include']+[f'/I{SDK}\\Include\\{V}\\{n}' for n in ('ucrt','shared','um','winrt')]
DEF='UNICODE _UNICODE WIN32_LEAN_AND_MEAN NOMINMAX _CRT_SECURE_NO_WARNINGS _WIN32_WINNT=0x0601 WINVER=0x0601 NTDDI_VERSION=0x06010000'.split()
def run(cmd,cwd,env):
    p=subprocess.run([str(c) for c in cmd],cwd=cwd,env=env,capture_output=True); return p.returncode,(p.stdout+p.stderr).decode('mbcs','replace')
def build(arch,exe,sources,extra_inc,libs,rc,flags=()):
    w=W/'obj'/arch; w.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,LIB=';'.join([f'{VC}\\lib\\{arch}',f'{SDK}\\Lib\\{V}\\ucrt\\{arch}',f'{SDK}\\Lib\\{V}\\um\\{arch}']))
    cl=VC/'bin/Hostx64'/arch/'cl.exe'
    base=[cl,'/nologo','/utf-8','/EHsc','/MT','/O2','/Gy','/std:c++latest','/c','/ifcSearchDir',w]+['/D'+d for d in DEF]+INC+[f'/I{i}' for i in extra_inc]
    std=[VC/'modules/std.ixx',VC/'modules/std.compat.ixx']
    units=[]
    for f in std+sources:
        t=f.read_text(encoding='utf-8-sig',errors='replace')
        m=re.search(r'^\s*export\s+module\s+([\w.:]+)\s*;',t,re.M); own=re.search(r'^\s*module\s+([\w.:]+)\s*;',t,re.M)
        deps=set(re.findall(r'^\s*(?:export\s+)?import\s+([\w.:]+)\s*;',t,re.M))
        base_mod=((m or own) and (m or own)[1].split(':')[0]) or ''; deps={base_mod+d if d[0]==':' else d for d in deps}
        if own and not m: deps.add(own[1])
        units.append((f,m and m[1],deps))
    names={n for _,n,_ in units if n}; miss={d for _,_,ds in units for d in ds}-names
    if miss: sys.exit(f'{arch}: missing modules {miss}')
    done=set(); pend=list(units); objs=[]
    fresh=set()
    def one(u):
        f,n,ds=u; o=w/f'{f.parent.name}_{f.name}.obj'
        if o.exists() and o.stat().st_mtime>f.stat().st_mtime and not ds&fresh: return u,o,0,''
        if n: fresh.add(n)
        o.unlink(missing_ok=True)
        a=base+(['/interface','/TP','/ifcOutput',w/f"{n.replace(':','-')}.ifc"] if n else [])+[f,f'/Fo{o}']
        return u,o,*run(a,w,env)
    with ThreadPoolExecutor(6) as ex:
        while pend:
            ready=[u for u in pend if u[2]<=done and (u[1] or all(x[1] is None for x in pend) )] or [u for u in pend if u[2]<=done]
            bad=False
            for u,o,rcode,txt in ex.map(one,ready):
                objs.append(o); pend.remove(u)
                if rcode: bad=True; print(f'{arch} {u[0].name}\n'+'\n'.join([l for l in txt.splitlines() if 'error' in l][:8]))
                elif u[1]: done.add(u[1])
            if bad: sys.exit(1)
    res=w/(rc.stem+'.res'); c,t=run([RCEXE,'/nologo']+INC and [RCEXE,'/nologo',*[f'/I{SDK}\\Include\\{V}\\{n}' for n in ('ucrt','shared','um')],f'/I{rc.parent}',f'/fo{res}',rc],rc.parent,env)
    if c: sys.exit('rc: '+t)
    c,t=run([VC/'bin/Hostx64'/arch/'link.exe','/nologo','/OPT:REF','/OPT:ICF','/INCREMENTAL:NO','/MANIFEST:NO','/SUBSYSTEM:WINDOWS',*flags,f'/OUT:{OUT/exe}',*objs,res,*libs],w,env)
    print(f'{arch} link {exe} rc={c}',t[-1500:]); return c
C=G/'LEPCommon'; T0=W/'tomlkitpp/tomlkitpp'; T=W/'obj/toml'; T.mkdir(parents=True,exist_ok=True)
# MSVC's `import std` has no global uint8_t etc.; build from copies that import std.compat.
for f in T0.iterdir():
    if f.suffix in('.ixx','.cpp','.hpp'):
        t=f.read_text(encoding='utf-8-sig').replace('import std;','import std.compat;'); d=T/f.name
        if not d.exists() or d.read_text(encoding='utf-8')!=t: d.write_text(t,encoding='utf-8')
# Hard-coded Simplified Chinese messages become Traditional in the build copies; the repo stays as upstream wrote it.
from zhtw import literals
S=W/'obj/src'
for d in ('LEPCommon','LEP','LEP/Gui','LEPShellExt'):
    (S/d).mkdir(parents=True,exist_ok=True)
    for f in (G/d).iterdir():
        if f.suffix in('.ixx','.cpp','.hpp'):
            t=f.read_text(encoding='utf-8-sig').replace('\r\n','\n'); q=S/d/f.name
            t=t if f.name=='I18n.cpp' else literals(t)
            if not q.exists() or q.read_text(encoding='utf-8')!=t: q.write_text(t,encoding='utf-8')
C=S/'LEPCommon'
common=[f for f in sorted(C.iterdir()) if f.suffix in('.ixx','.cpp')]
lep=[f for d in (S/'LEP',S/'LEP/Gui') for f in sorted(d.iterdir()) if f.suffix in('.ixx','.cpp')]
toml=[f for f in sorted(T.iterdir()) if f.suffix in('.ixx','.cpp')]
L64='kernel32 user32 gdi32 advapi32 shell32 shlwapi ole32 oleaut32 uuid comctl32 comdlg32 crypt32 winhttp'.split()
with ThreadPoolExecutor(2) as ex:
    a=ex.submit(build,'x64','LEP.exe',toml+common+lep,[C,T],[l+'.lib' for l in L64],G/'LEP/LEP.rc')
    b=ex.submit(build,'x86','LEPHelper_x86.exe',[C/'LocaleEmulatorPlus.ixx',G/'LEPHelper/main.cpp'],[C],['kernel32.lib','user32.lib','shell32.lib','advapi32.lib'],G/'LEPHelper/LEPHelper.rc')
    rc=a.result() or b.result()
rc=rc or build('x86','UAO-Test.exe',[G/'UAOTest/UAOTest.cpp'],[],['kernel32.lib','user32.lib','gdi32.lib'],G/'UAOTest/UAOTest.rc')
shell=[f for f in sorted((S/'LEPShellExt').iterdir()) if f.suffix in('.ixx','.cpp')]
sys.exit(rc or build('x64','LEPShellExt.dll',toml+common+shell,[C,T],[l+'.lib' for l in L64],G/'LEPShellExt/LEPShellExt.rc',['/DLL','/IMPLIB:'+str(W/'obj/x64/LEPShellExt.lib')]))
