@echo off
REM This script runs the agent inside the 'local-agent-env' conda environment.
REM Make sure you have created this environment first as per the setup instructions.

ECHO Starting Local AI Agent using Conda environment 'local-agent-env'...

conda run -n local-agent-env python -m src.main

pause