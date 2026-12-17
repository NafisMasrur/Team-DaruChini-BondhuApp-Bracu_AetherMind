@echo off
rem Reset the local demo to the lean Demo Day story (see DEMO-RUNSHEET.md). Run it before every rehearsal.
rem   reset-demo.cmd           lean demo (X School, Class 10 Section A of 50, Tasnim, one teacher, one admin)
rem   reset-demo.cmd --full    put the full demo back (1,000 students, 20 sections)
rem   reset-demo.cmd --check   only show what the demo db holds now
cd /d "%~dp0backend"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" -m tools.demo_lean %*
pause
