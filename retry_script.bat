@echo off
if not exist retry_counter.txt (
    echo 1 > retry_counter.txt
    echo Attempt 1: Simulating failure...
    exit /b 1
)
set /p count=<retry_counter.txt
if %count% LSS 3 (
    set /a count+=1
    echo %count% > retry_counter.txt
    echo Attempt %count%: Still failing...
    exit /b 1
) else (
    echo Attempt 3: Success!
    del retry_counter.txt
    exit /b 0
)
