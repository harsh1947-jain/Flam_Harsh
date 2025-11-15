#!/usr/bin/env python3
"""
Helper script to enqueue jobs without dealing with JSON escaping
Usage: python enqueue.py <job_id> <command> [max_retries]
"""

import sys
import subprocess
import json

if len(sys.argv) < 3:
    print("Usage: python enqueue.py <job_id> <command> [max_retries]")
    print("\nExamples:")
    print('  python enqueue.py job1 "echo Hello"')
    print('  python enqueue.py job2 "sleep 5" 5')
    sys.exit(1)

job_id = sys.argv[1]
command = sys.argv[2]
max_retries = int(sys.argv[3]) if len(sys.argv) > 3 else 3

job = {
    "id": job_id,
    "command": command,
    "max_retries": max_retries
}

# Call queuectl with properly formatted JSON
result = subprocess.run(
    ['python', 'queuectl.py', 'enqueue', json.dumps(job)],
    capture_output=True,
    text=True
)

print(result.stdout, end='')
if result.stderr:
    print(result.stderr, end='')

sys.exit(result.returncode)
