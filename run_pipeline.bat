@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
python -m app.automation.run_pipeline