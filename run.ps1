$ErrorActionPreference = "Stop"

$python = "python"
$bundledPython = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if (Test-Path $bundledPython) {
    $python = $bundledPython
}

& $python code\main.py `
    --tickets support_issues\support_tickets.csv `
    --corpus data `
    --output output.csv `
    --log run_log.txt `
    --show
