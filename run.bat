@echo off
set PYTHON=python
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
  set PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
)
"%PYTHON%" code\main.py --tickets support_issues\support_tickets.csv --corpus data --output output.csv --log run_log.txt --show
