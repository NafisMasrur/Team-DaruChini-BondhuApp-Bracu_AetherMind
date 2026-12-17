@echo off
rem Reset the local demo to the lean Demo Day story (see DEMO-RUNSHEET.md). Run it before every rehearsal.
rem   reset-demo.cmd           lean demo (Tasnim clean, one live exam, Class 10 Section A)
rem   reset-demo.cmd --full    put the full demo back (1,000 students, 20 sections)
rem   reset-demo.cmd --check   only show what the demo db holds now
cd /d "%~dp0backend"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" -m tools.demo_lean %*
pause
