# CPU sampling of one case with xperf (Windows Performance Toolkit, run as administrator).
# Symbols come from the profiling build's PDB files.
# usage: xperf_run.ps1 -Exe <target>\profiling\solidcraft-cli.exe -Case <cases>\n816.json -Out <dir>
param([string]$Exe, [string]$Case, [string]$Out)
$X = 'C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\xperf.exe'
$dir = Split-Path $Exe
$env:_NT_SYMBOL_PATH = "$dir\deps;$dir"
Set-Location $Out
& $X -on PROC_THREAD+LOADER+PROFILE -stackwalk Profile -SetProfInt 10000
& $Exe run $Case | Out-File cli.log
& $X -d trace.etl
& $X -i trace.etl -symbols -o butterfly.txt -a stack -butterfly 200
& $X -i trace.etl -symbols -o profile.txt -a profile -detail
# Then: python xperf/top.py butterfly.txt (inclusive samples per function), xperf/tree.py for a subtree.
