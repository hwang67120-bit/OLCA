@echo off
rem OLCA desktop pet. Usage: run-pet.bat [--url http://localhost:8080]
start "" pythonw "%~dp0olca_pet.py" %*
