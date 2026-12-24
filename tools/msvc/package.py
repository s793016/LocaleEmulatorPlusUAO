"""Collect the release files and zip them: out/LocaleEmulatorPlusUAO-<version>-x64.zip."""
import re, shutil, zipfile
from pathlib import Path
G = Path(__file__).resolve().parents[2]; B = G / 'out/msvc/bin'; core = G.parent / 'LocaleEmulatorPlus-Core/out'
ver = re.search(r'LEP_APP_VERSION_STR "([^"]+)"', (G / 'LEPCommon/LEPMacros.hpp').read_text(encoding='utf-8-sig'))[1]
name = 'LocaleEmulatorPlusUAO'; dist = G / 'out/msvc/dist' / name
if dist.exists(): shutil.rmtree(dist)
(dist / 'locales').mkdir(parents=True)
files = [B / f for f in ('LEP.exe', 'LEPHelper_x86.exe', 'LEPShellExt.dll', 'UAO-Test.exe')]
files += [core / a / f'{n}_{a}.dll' for a in ('x86', 'x64') for n in ('LoaderDll', 'LocaleEmulatorPlus')]
files += [G / 'assets/c_uao.nls', G / 'LICENSE.txt', G / 'README.md', G / 'README.EN.md']
for f in files: shutil.copy2(f, dist / f.name)
for f in (G / 'assets/locales').glob('*.toml'): shutil.copy2(f, dist / 'locales' / f.name)
out = G / f'out/{name}-{ver}-x64.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(dist.rglob('*')):
        if f.is_file(): z.write(f, f.relative_to(dist.parent))
print(out)
