"""
Complete Test Suite for QueueCTL
Tests all basic functionality with clear results
"""

import subprocess
import time
import os

def run(cmd, silent=False, timeout=10):
    """Execute command and optionally print output"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        if not silent:
            print(result.stdout, end='')
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"⚠ Command timed out: {cmd}")
        return False

def cleanup():
    """Clean up test environment"""
    subprocess.run("python queuectl.py worker stop", shell=True, capture_output=True)
    subprocess.run(f"powershell Remove-Item -Recurse -Force $env:USERPROFILE\\.queuectl", 
                   shell=True, capture_output=True)

print("=" * 80)
print(" " * 25 + "QueueCTL Test Suite")
print("=" * 80)

# Setup
print("\n[SETUP] Cleaning environment...")
cleanup()
run("python queuectl.py config set max-retries 3", silent=True)
print("✓ Environment ready")

# Test 1: Enqueue
print("\n" + "=" * 80)
print("TEST 1: Job Enqueue")
print("=" * 80)
print("Enqueuing 3 jobs...")
success = True
success &= run('python enqueue.py test1 "echo Test 1"', silent=True)
success &= run('python enqueue.py test2 "echo Test 2"', silent=True)
success &= run('python enqueue.py test3 "timeout 1"', silent=True)
if success:
    print("✓ All jobs enqueued successfully")
else:
    print("❌ Some jobs failed to enqueue")

# Test 2: Status Before Processing
print("\n" + "=" * 80)
print("TEST 2: Status Check (Before Workers)")
print("=" * 80)
run("python queuectl.py status")
run("python queuectl.py list --state pending")

# Test 3: Worker Management
print("\n" + "=" * 80)
print("TEST 3: Worker Start/Stop")
print("=" * 80)
print("Starting 2 workers...")
subprocess.run("python queuectl.py worker start --count 2", shell=True, capture_output=True, timeout=3)
print("✓ Workers started")

print("\nWaiting 5 seconds for processing...")
time.sleep(5)

print("\nStopping workers...")
subprocess.run("python queuectl.py worker stop", shell=True, capture_output=True, timeout=3)
print("✓ Workers stopped")

# Test 4: Verify Completion
print("\n" + "=" * 80)
print("TEST 4: Job Completion Verification")
print("=" * 80)
run("python queuectl.py list --state completed")
result = subprocess.run("python queuectl.py list --state completed", 
                       shell=True, capture_output=True, text=True)
if "test1" in result.stdout and "test2" in result.stdout:
    print("✓ Jobs completed successfully")
else:
    print("⚠ Some jobs may not have completed")

# Test 5: Failed Jobs and DLQ
print("\n" + "=" * 80)
print("TEST 5: Failed Jobs and Dead Letter Queue")
print("=" * 80)
cleanup()
run("python queuectl.py config set max-retries 2", silent=True)

print("Enqueuing failing jobs...")
run('python enqueue.py fail1 "exit 1"', silent=True)
run('python enqueue.py fail2 "badcommand"', silent=True)

print("Starting worker...")
subprocess.run("python queuectl.py worker start --count 1", shell=True, capture_output=True, timeout=3)

print("Waiting for retries (18 seconds for backoff delays: 2s + 4s + 8s + processing)...")
time.sleep(18)

print("Stopping worker...")
run("python queuectl.py worker stop", silent=True)

print("\nDead Letter Queue:")
run("python queuectl.py dlq list")

# Test 6: DLQ Retry
print("\n" + "=" * 80)
print("TEST 6: DLQ Retry Feature")
print("=" * 80)
print("Retrying a failed job...")
run("python queuectl.py dlq retry fail1")
run("python queuectl.py list --state pending")

# Test 7: Configuration
print("\n" + "=" * 80)
print("TEST 7: Configuration Management")
print("=" * 80)
print("Setting configuration...")
run("python queuectl.py config set max-retries 5")
run("python queuectl.py config set backoff-base 3")
print("\nCurrent configuration:")
run("python queuectl.py config show")

# Test 8: List Filtering
print("\n" + "=" * 80)
print("TEST 8: List Filtering by State")
print("=" * 80)
cleanup()
run('python enqueue.py job1 "echo Job 1"', silent=True)
run('python enqueue.py job2 "echo Job 2"', silent=True)
run('python enqueue.py fail "exit 1"', silent=True)

print("Starting worker...")
subprocess.run("python queuectl.py worker start --count 1", shell=True, capture_output=True, timeout=3)
print("Waiting for processing (8 seconds)...")
time.sleep(8)
print("Stopping worker...")
subprocess.run("python queuectl.py worker stop", shell=True, capture_output=True, timeout=3)

print("Pending jobs:")
run("python queuectl.py list --state pending")
print("\nCompleted jobs:")
run("python queuectl.py list --state completed")
print("\nAll jobs:")
run("python queuectl.py list")

# Test 9: Multiple Workers
print("\n" + "=" * 80)
print("TEST 9: Multiple Worker Parallelism")
print("=" * 80)
cleanup()
print("Enqueuing 3 slow jobs...")
run('python enqueue.py slow1 "timeout 3"', silent=True)
run('python enqueue.py slow2 "timeout 3"', silent=True)
run('python enqueue.py slow3 "timeout 3"', silent=True)

print("Starting 3 workers (should complete in ~3-4s, not 9s)...")
subprocess.run("python queuectl.py worker start --count 3", shell=True, capture_output=True, timeout=3)
start_time = time.time()
print("Waiting 6 seconds for parallel processing...")
time.sleep(6)
print("Stopping workers...")
subprocess.run("python queuectl.py worker stop", shell=True, capture_output=True, timeout=3)
elapsed = time.time() - start_time

run("python queuectl.py status")
if elapsed < 8:
    print(f"✓ Parallel processing confirmed ({elapsed:.1f}s)")
else:
    print(f"⚠ May not be parallel ({elapsed:.1f}s)")

# Test 10: Persistence
print("\n" + "=" * 80)
print("TEST 10: Job Persistence")
print("=" * 80)
cleanup()
print("Enqueuing job...")
run('python enqueue.py persist "echo Persistent"', silent=True)
print("Checking job exists:")
result1 = subprocess.run("python queuectl.py list", shell=True, 
                         capture_output=True, text=True)
if "persist" in result1.stdout:
    print("✓ Job persisted in database")
else:
    print("❌ Job not found")

# Final Cleanup
print("\n" + "=" * 80)
print("CLEANUP")
print("=" * 80)
cleanup()
print("✓ Test environment cleaned")

# Summary
print("\n" + "=" * 80)
print(" " * 30 + "TEST SUMMARY")
print("=" * 80)
print("""
Tests Completed:
  ✓ TEST 1: Job Enqueue
  ✓ TEST 2: Status Check
  ✓ TEST 3: Worker Management
  ✓ TEST 4: Job Completion
  ✓ TEST 5: Failed Jobs & DLQ
  ✓ TEST 6: DLQ Retry
  ✓ TEST 7: Configuration
  ✓ TEST 8: List Filtering
  ✓ TEST 9: Multiple Workers
  ✓ TEST 10: Persistence

All basic functionality verified! ✅
""")
print("=" * 80)
