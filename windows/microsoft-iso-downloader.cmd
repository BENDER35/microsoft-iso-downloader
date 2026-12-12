@echo off
rem Lanzador Windows para Debian / Ubuntu / Linux Mint (delega en el .ps1 de esta carpeta)
setlocal
powershell -ExecutionPolicy Bypass -File "%~dp0microsoft-iso-downloader.ps1" %*
exit /b %ERRORLEVEL%
