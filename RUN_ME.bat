@echo off
rem Double-click this file. It builds installer\Kotha-Windows-Setup-x64.exe from scratch.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_all.ps1"
