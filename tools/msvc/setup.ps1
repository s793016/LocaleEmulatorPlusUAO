# Prepare out\msvc: an SDK view with the stand-in km headers, our own patched copy of link.exe, and tomlkitpp.
param(
    [string]$VsRoot = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools',
    [string]$KitsRoot = 'C:\Program Files (x86)\Windows Kits\10',
    [string]$MsvcVersion = '14.44.35207'
)
$ErrorActionPreference = 'Stop'
$v = '10.0.26100.0'
$w = Join-Path (Resolve-Path "$PSScriptRoot\..\..") 'out\msvc'
$vc = "$VsRoot\VC\Tools\MSVC\$MsvcVersion"
foreach ($p in "$vc\bin\Hostx64\x64\cl.exe", "$KitsRoot\Include\$v\um\Windows.h", "$KitsRoot\bin\$v\x64\rc.exe") { if (-not (Test-Path $p)) { throw "Not found: $p" } }
New-Item -ItemType Directory -Force "$w\sdk\Include\$v\km", "$w\sdk\Lib" | Out-Null
Copy-Item "$PSScriptRoot\km\*.h" "$w\sdk\Include\$v\km"
foreach ($d in 'ucrt', 'shared', 'um', 'winrt') { if (-not (Test-Path "$w\sdk\Include\$v\$d")) { New-Item -ItemType Junction "$w\sdk\Include\$v\$d" -Target "$KitsRoot\Include\$v\$d" | Out-Null } }
if (-not (Test-Path "$w\sdk\Lib\$v")) { New-Item -ItemType Junction "$w\sdk\Lib\$v" -Target "$KitsRoot\Lib\$v" | Out-Null }
if (-not (Test-Path "$w\link")) { Copy-Item -Recurse "$vc\bin\Hostx64\x86" "$w\link" }
Set-Content -Encoding utf8 "$w\vs.txt" $VsRoot
Set-Content -Encoding utf8 "$w\vc.txt" $vc
Set-Content -Encoding utf8 "$w\kits.txt" $KitsRoot
if (-not (Test-Path "$w\tomlkitpp")) { git clone --quiet --depth 1 --branch v1.0.2 https://github.com/julixian/tomlkitpp.git "$w\tomlkitpp"; if ($LASTEXITCODE) { throw 'git clone failed' } }
python "$PSScriptRoot\patch_linker.py"
if ($LASTEXITCODE) { throw 'patch_linker.py failed' }
Write-Host "Ready: $w"
