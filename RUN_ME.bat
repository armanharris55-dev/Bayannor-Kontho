@echo off
rem Double-click this file. It builds installer\July36-Windows-Setup-x64.exe from scratch.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_all.ps1"
