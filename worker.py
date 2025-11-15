"""
Worker process for QueueCTL
Handles job execution, retry logic, and state management
"""

import subprocess
import time
import signal
import sys
from datetime import datetime
import datetime as dt

from database import Database
from config import load_config, calculate_backoff

def execute_command(command):
    """Execute a shell command and return exit code, stdout, stderr"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=300
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, '', 'Command timed out'
    except Exception as e:
        return -1, '', str(e)

def process_job(db, job):
    """Process a single job: execute, handle result, update state"""
    job_id = job['id']
    
    db.update_job(job_id, {'state': 'processing'})
    
    print(f"[Worker] Processing job '{job_id}': {job['command']}")
    exit_code, stdout, stderr = execute_command(job['command'])
    
    if exit_code == 0:
        db.update_job(job_id, {'state': 'completed'})
        print(f"[Worker] Job '{job_id}' completed successfully")
    else:
        attempts = job['attempts'] + 1
        max_retries = job['max_retries']
        
        if attempts >= max_retries:
            db.update_job(job_id, {'state': 'dead', 'attempts': attempts})
            print(f"[Worker] Job '{job_id}' moved to DLQ after {attempts} attempts")
        else:
            backoff_delay = calculate_backoff(attempts)
            db.update_job(job_id, {'state': 'pending', 'attempts': attempts})
            print(f"[Worker] Job '{job_id}' failed (attempt {attempts}/{max_retries}), will retry in {backoff_delay}s")
            time.sleep(backoff_delay)

def worker_loop():
    """Main worker loop: poll for jobs and process them"""
    print("[Worker] Started")
    
    def signal_handler(sig, frame):
        print("\n[Worker] Shutting down gracefully...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    while True:
        db = Database()
        job = db.get_pending_job()
        
        if job:
            process_job(db, job)
        else:
            time.sleep(2)
        
        db.close()
