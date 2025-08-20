@echo off
echo Starting Video Metadata Reader...

REM Try to use system Python on macOS if available
if exist "C:\Windows\System32\cmd.exe" (
    python video_metadata_reader.py
) else (
    REM On macOS, try system Python first
    /usr/bin/python3 video_metadata_reader.py 2>nul || python3 video_metadata_reader.py
)
pause
