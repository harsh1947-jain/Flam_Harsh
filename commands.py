"""
CLI commands for QueueCTL
Handles all user-facing commands
"""

import json
import subprocess
import sys
import os
import signal
import sqlite3
from pathlib import Path

from database import Database
from config import load_config, save_config, DEFAULT_CONFIG

WORKER_PID_FILE = Path.home() / '.queuectl' / 'workers.pid'

def enqueue_job(args):
    """Add a new job to the queue"""
    try:
        job_spec = args.job_spec.strip()
        
        try:
            job_data = json.loads(job_spec)
        except json.JSONDecodeError:
            job_spec = job_spec.replace("'", '"').replace('"', '"').replace('"', '"')
            job_data = json.loads(job_spec)
        
        if 'id' not in job_data or 'command' not in job_data:
            print("Error: Job must have 'id' and 'command' fields")
            return
        
        config = load_config()
        job_data.setdefault('max_retries', config['max_retries'])
        
        db = Database()
        db.add_job(job_data)
        db.close()
        print(f"Job '{job_data['id']}' enqueued successfully")
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format")
        print(f"Received: {args.job_spec}")
        print(f"\nTip: Use the helper script:")
        print('  python enqueue.py job1 "echo test"')
    except sqlite3.IntegrityError:
        print(f"Error: Job with id '{job_data['id']}' already exists")

def start_workers(args):
    """Start worker processes"""
    count = args.count
    pids = []
    
    for i in range(count):
        if os.name == 'nt':  # Windows
            proc = subprocess.Popen([sys.executable, 'queuectl.py', 'worker', 'run'],
                                   creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        else:
            proc = subprocess.Popen([sys.executable, 'queuectl.py', 'worker', 'run'])
        pids.append(proc.pid)
        print(f"Started worker {i+1} with PID {proc.pid}")
    
    WORKER_PID_FILE.parent.mkdir(exist_ok=True)
    with open(WORKER_PID_FILE, 'w') as f:
        json.dump(pids, f)
    
    print(f"\nStarted {count} worker(s)")

def stop_workers(args):
    """Stop all worker processes"""
    if not WORKER_PID_FILE.exists():
        print("No workers running")
        return
    
    with open(WORKER_PID_FILE) as f:
        pids = json.load(f)
    
    for pid in pids:
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['taskkill', '/PID', str(pid), '/F'], 
                             capture_output=True)
            else:
                os.kill(pid, signal.SIGTERM)
            print(f"Stopped worker with PID {pid}")
        except Exception as e:
            print(f"Could not stop worker {pid}: {e}")
    
    WORKER_PID_FILE.unlink()
    print("All workers stopped")

def show_status(args):
    """Display queue status"""
    db = Database()
    status = db.get_status()
    
    print("\n=== Queue Status ===")
    print(f"Pending:    {status.get('pending', 0)}")
    print(f"Processing: {status.get('processing', 0)}")
    print(f"Completed:  {status.get('completed', 0)}")
    print(f"Failed:     {status.get('failed', 0)}")
    print(f"Dead (DLQ): {status.get('dead', 0)}")
    
    if WORKER_PID_FILE.exists():
        with open(WORKER_PID_FILE) as f:
            pids = json.load(f)
        print(f"\nActive Workers: {len(pids)}")
        for pid in pids:
            print(f"  - PID {pid}")
    else:
        print("\nActive Workers: 0")
    
    db.close()

def list_jobs(args):
    """List jobs, optionally filtered by state"""
    db = Database()
    jobs = db.list_jobs(args.state)
    
    if not jobs:
        print(f"No jobs found" + (f" with state '{args.state}'" if args.state else ""))
        db.close()
        return
    
    print(f"\n{'ID':<20} {'State':<12} {'Command':<40}")
    print("-" * 75)
    
    for job in jobs:
        print(f"{job['id']:<20} {job['state']:<12} {job['command']:<40}")
    
    db.close()

def dlq_list(args):
    """List jobs in Dead Letter Queue"""
    db = Database()
    jobs = db.list_jobs('dead')
    
    if not jobs:
        print("DLQ is empty")
        db.close()
        return
    
    print(f"\n{'ID':<20} {'Command':<40}")
    print("-" * 65)
    
    for job in jobs:
        print(f"{job['id']:<20} {job['command']:<40}")
    
    db.close()

def dlq_retry(args):
    """Retry a job from Dead Letter Queue"""
    db = Database()
    job = db.get_job(args.job_id)
    
    if not job:
        print(f"Job '{args.job_id}' not found")
        db.close()
        return
    
    if job['state'] != 'dead':
        print(f"Job '{args.job_id}' is not in DLQ (current state: {job['state']})")
        db.close()
        return
    
    db.update_job(args.job_id, {
        'state': 'pending',
        'attempts': 0
    })
    
    print(f"Job '{args.job_id}' moved back to pending queue")
    db.close()

def config_set(args):
    """Set a configuration value"""
    config = load_config()
    
    key = args.key.replace('-', '_')
    if key not in DEFAULT_CONFIG:
        print(f"Unknown config key: {args.key}")
        return
    
    try:
        value = int(args.value)
        config[key] = value
        save_config(config)
        print(f"Config updated: {args.key} = {value}")
    except ValueError:
        print(f"Invalid value: {args.value} (must be an integer)")

def config_show(args):
    """Show current configuration"""
    config = load_config()
    print("\n=== Configuration ===")
    for key, value in config.items():
        print(f"{key.replace('_', '-')}: {value}")
