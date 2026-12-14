@for /d %%d in ("%~dp0ffmpeg-*") do @set "PATH=%~dp0;%%d\bin;%PATH%"
@"%~dp0python.exe" "%~dp0main.py"
