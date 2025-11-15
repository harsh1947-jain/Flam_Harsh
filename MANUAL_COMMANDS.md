# Manual Test Commands - Copy and Paste These

## Clean Start
```powershell
python queuectl.py worker stop
Remove-Item -Recurse -Force $env:USERPROFILE\.queuectl
python queuectl.py config set max-retries 3
```

## Enqueue Jobs

### Successful Jobs (will complete on first try)
```powershell
python enqueue.py success1 "echo Job completed successfully"
python enqueue.py success2 "echo Processing finished"  
python enqueue.py success3 "timeout 1"
```

### Jobs that will FAIL and go to DLQ
```powershell
python enqueue.py fail1 "exit 1"
python enqueue.py fail2 "nonexistentcommand"
python enqueue.py fail3 "python -c exit(1)"
```

## Check Status Before Processing
```powershell
python queuectl.py status
python queuectl.py list
```

## Start Workers
```powershell
python queuectl.py worker start --count 2
```

## Wait and Check Progress
```powershell
# Wait 5 seconds
timeout 5
python queuectl.py status

# Wait another 5 seconds
timeout 5
python queuectl.py status

# Wait another 10 seconds for all retries
timeout 10
python queuectl.py status
```

## View Final Results
```powershell
# Show completed jobs
python queuectl.py list --state completed

# Show dead letter queue (failed jobs)
python queuectl.py dlq list

# Show full status
python queuectl.py status
```

## Test DLQ Retry
```powershell
# Retry a failed job
python queuectl.py dlq retry fail1

# Check it's back in pending
python queuectl.py list --state pending
```

## Cleanup
```powershell
python queuectl.py worker stop
```

---

## Expected Results:

✅ **Completed** (3 jobs):
- success1, success2, success3

❌ **Dead Letter Queue** (3 jobs after 3 retries each):
- fail1, fail2, fail3

🔄 **Retry Pattern**:
- Attempt 1: Immediate
- Attempt 2: After 2 seconds (2^1)
- Attempt 3: After 4 seconds (2^2)
- Move to DLQ: After 8 seconds (2^3)
