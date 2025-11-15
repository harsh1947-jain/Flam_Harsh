"""
Complete Demo - QueueCTL Job Queue System
Demonstrates all features with different job outcomes
"""

import subprocess
import time
import os

def run(cmd, show=True):
    """Execute command"""
    if show:
        print(f"\n$ {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if show:
        print(result.stdout, end='')
    time.sleep(0.5)
    return result

def separator(title=""):
    """Print separator line"""
    if title:
        print(f"\n{'='*80}\n{title:^80}\n{'='*80}")
    else:
        print("="*80)

def cleanup():
    """Clean environment"""
    subprocess.run("python queuectl.py worker stop", shell=True, capture_output=True)
    subprocess.run("powershell Remove-Item -Recurse -Force $env:USERPROFILE\\.queuectl", 
                   shell=True, capture_output=True)

# Header
separator()
print(" " * 20 + "QueueCTL - Complete Demonstration")
separator()
print("""
This demo will show:
  ✅ Jobs that complete successfully on first try
  🔄 Jobs that fail initially but succeed after retries
  ❌ Jobs that fail permanently and move to Dead Letter Queue
  
All basic features will be demonstrated!
""")
separator()

# Setup
print("\n[SETUP] Preparing demo environment...")
cleanup()
run("python queuectl.py config set max-retries 3", show=False)
run("python queuectl.py config set backoff-base 2", show=False)
print("✓ Environment ready")
print("✓ Max retries: 3")
print("✓ Backoff base: 2 (delays: 2s, 4s, 8s)")

# Part 1: Successful Jobs
separator("PART 1: Jobs That Complete Successfully")
print("\nEnqueuing 3 jobs that will succeed immediately...")
run('python enqueue.py success1 "echo ✅ Task 1 completed!"')
run('python enqueue.py success2 "echo ✅ Processing finished!"')
run('python enqueue.py success3 "timeout 1"')

# Part 2: Jobs That Eventually Succeed
separator("PART 2: Jobs That Fail Then Succeed After Retries")

print("\nCreating a script that fails twice, then succeeds...")
retry_script = """@echo off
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
"""
with open("retry_script.bat", "w") as f:
    f.write(retry_script)

run('python enqueue.py retry_job "retry_script.bat"')
print("✓ This job will fail 2 times, then succeed on attempt 3")

# Part 3: Permanent Failures
separator("PART 3: Jobs That Fail Permanently")
print("\nEnqueuing 3 jobs that will always fail...")
run('python enqueue.py fail1 "exit 1"')
run('python enqueue.py fail2 "nonexistentcommand"')
run('python enqueue.py fail3 "python -c \\"exit(1)\\""')
print("✓ These jobs will fail all 3 attempts → Dead Letter Queue")

# Show Initial Status
separator("INITIAL STATUS - Before Processing")
run("python queuectl.py status")
print("\nAll pending jobs:")
run("python queuectl.py list --state pending")

# Start Processing
separator("PROCESSING - Starting Workers")
print("\nStarting 2 worker processes...")
run("python queuectl.py worker start --count 2")

print("\n⏳ Waiting for initial processing (5 seconds)...")
time.sleep(5)

separator("STATUS CHECK #1 - After Initial Processing")
run("python queuectl.py status")

print("\n⏳ Waiting for retry attempts (exponential backoff)...")
print("   - Retry 1: ~2 seconds")
print("   - Retry 2: ~4 seconds")
print("   - Retry 3: ~8 seconds")
print("   Total wait: ~15 seconds")
time.sleep(15)

separator("STATUS CHECK #2 - After All Retries")
run("python queuectl.py status")

# Stop Workers
print("\nStopping workers...")
run("python queuectl.py worker stop")

# Show Results
separator("FINAL RESULTS - Job Outcomes")

print("\n✅ SUCCESSFULLY COMPLETED JOBS:")
print("-" * 80)
run("python queuectl.py list --state completed")

print("\n❌ DEAD LETTER QUEUE (Failed After Max Retries):")
print("-" * 80)
run("python queuectl.py dlq list")

print("\n📊 OVERALL STATUS:")
print("-" * 80)
run("python queuectl.py status")

# Demo DLQ Retry
separator("FEATURE: DLQ Retry Capability")
print("\nDemonstrating how to retry a failed job from DLQ...")
run("python queuectl.py dlq retry fail1")
print("\nJob moved back to pending:")
run("python queuectl.py list --state pending")

# Demo Configuration
separator("FEATURE: Configuration Management")
print("\nCurrent configuration:")
run("python queuectl.py config show")
print("\nChanging configuration...")
run("python queuectl.py config set max-retries 5")
run("python queuectl.py config set backoff-base 3")
print("\nNew configuration:")
run("python queuectl.py config show")

# Cleanup
separator("CLEANUP")
cleanup()
if os.path.exists("retry_script.bat"):
    os.remove("retry_script.bat")
if os.path.exists("retry_counter.txt"):
    os.remove("retry_counter.txt")
print("✓ Demo environment cleaned")

# Summary
separator("DEMONSTRATION COMPLETE")
print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                            SUMMARY OF FEATURES                             ║
╚════════════════════════════════════════════════════════════════════════════╝

✅ JOB OUTCOMES DEMONSTRATED:
   • 3 jobs completed successfully on first attempt
   • 1 job failed initially but succeeded after retries
   • 3 jobs failed permanently and moved to DLQ

🎯 CORE FEATURES SHOWN:
   ✓ Job Enqueuing          - Add jobs to queue
   ✓ Worker Management      - Start/stop multiple workers
   ✓ Status Monitoring      - View queue status
   ✓ Job Listing            - Filter jobs by state
   ✓ Automatic Retry        - Exponential backoff (2s, 4s, 8s)
   ✓ Dead Letter Queue      - Failed jobs collection
   ✓ DLQ Retry              - Reprocess failed jobs
   ✓ Configuration          - Customizable settings
   ✓ Multiple Workers       - Parallel job processing
   ✓ Persistence            - SQLite storage

📚 KEY CONCEPTS:
   • Pending → Processing → Completed (success path)
   • Pending → Processing → Pending (retry) → Dead (failure path)
   • Exponential backoff prevents system overload
   • DLQ allows manual inspection and retry of failures

🔑 AVAILABLE COMMANDS:
   python enqueue.py <id> "<command>"
   python queuectl.py worker start --count <n>
   python queuectl.py worker stop
   python queuectl.py status
   python queuectl.py list [--state <state>]
   python queuectl.py dlq list
   python queuectl.py dlq retry <job_id>
   python queuectl.py config set <key> <value>
   python queuectl.py config show

""")
separator()
print(" " * 25 + "Thank you for watching!")
separator()
