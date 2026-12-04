# Helper: find a Python interpreter for the canvas and write its path to -Out.
# Search order:
#   1. comfy-root.txt next to the repo
#   2. settings.json -> comfy.root
#   3. ..\python and ..\..\python  (canvas placed inside the ComfyUI package)
#   4. python.exe on PATH, then the py launcher
# Writes nothing when no interpreter is found.
param([string]$Out = "")

$ErrorActionPreference = 'SilentlyContinue'
$repo = Split-Path -Parent $PSScriptRoot

function Test-Exe([string]$p) {
    if ($p -and (Test-Path -LiteralPath $p -PathType Leaf)) { return (Resolve-Path -LiteralPath $p).Path }
    return ''
}

function Emit([string]$path) {
    if ($Out) { $path | Out-File -LiteralPath $Out -Encoding Default -NoNewline }
    else { Write-Output $path }
    exit 0
}

# 1 + 2: a ComfyUI root, then look for its bundled interpreter
$roots = @()
$txt = Join-Path $repo 'comfy-root.txt'
if (Test-Path -LiteralPath $txt) {
    $line = (Get-Content -LiteralPath $txt -TotalCount 1)
    if ($line) { $roots += $line.Trim() }
}
$set = Join-Path $repo 'settings.json'
if (Test-Path -LiteralPath $set) {
    try {
        $root = (Get-Content -LiteralPath $set -Raw | ConvertFrom-Json).comfy.root
        if ($root) { $roots += $root }
    } catch { }
}

foreach ($r in $roots) {
    foreach ($rel in @('python\python.exe', '..\python\python.exe',
                       'python_embeded\python.exe', '..\python_embeded\python.exe')) {
        $p = Join-Path $r $rel
        $hit = Test-Exe $p
        if ($hit) { Emit $hit }
    }
}

# 3: canvas sitting next to a portable python
foreach ($rel in @('..\python\python.exe', '..\..\python\python.exe')) {
    $hit = Test-Exe (Join-Path $repo $rel)
    if ($hit) { Emit $hit }
}

# 4: PATH
$cmd = Get-Command python.exe -ErrorAction SilentlyContinue
if ($cmd) { Emit $cmd.Source }
$py = Get-Command py.exe -ErrorAction SilentlyContinue
if ($py) {
    $found = & $py.Source -3 -c "import sys;print(sys.executable)" 2>$null
    if ($found) { Emit $found }
}

exit 1
