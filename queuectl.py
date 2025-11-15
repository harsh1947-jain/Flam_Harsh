#!/usr/bin/env python3
"""
QueueCTL - CLI-based background job queue system
Main entry point that handles CLI parsing and command routing
"""

import sys
import argparse

from commands import (
    enqueue_job, start_workers, stop_workers, show_status,
    list_jobs, dlq_list, dlq_retry, config_set, config_show
)
from worker import worker_loop

def main():
    parser = argparse.ArgumentParser(prog='queuectl', 
                                     description='CLI-based background job queue system')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Enqueue
    enqueue_parser = subparsers.add_parser('enqueue', help='Add a new job to the queue')
    enqueue_parser.add_argument('job_spec', help='JSON job specification')
    
    # Worker
    worker_parser = subparsers.add_parser('worker', help='Manage workers')
    worker_sub = worker_parser.add_subparsers(dest='action')
    
    start_parser = worker_sub.add_parser('start', help='Start workers')
    start_parser.add_argument('--count', type=int, default=1, help='Number of workers to start')
    
    worker_sub.add_parser('stop', help='Stop all workers')
    worker_sub.add_parser('run', help='Run worker (internal use)')
    
    # Status
    subparsers.add_parser('status', help='Show queue status')
    
    # List
    list_parser = subparsers.add_parser('list', help='List jobs')
    list_parser.add_argument('--state', help='Filter by state')
    
    # DLQ
    dlq_parser = subparsers.add_parser('dlq', help='Manage Dead Letter Queue')
    dlq_sub = dlq_parser.add_subparsers(dest='action')
    
    dlq_sub.add_parser('list', help='List jobs in DLQ')
    
    retry_parser = dlq_sub.add_parser('retry', help='Retry a job from DLQ')
    retry_parser.add_argument('job_id', help='Job ID to retry')
    
    # Config
    config_parser = subparsers.add_parser('config', help='Manage configuration')
    config_sub = config_parser.add_subparsers(dest='action')
    
    set_parser = config_sub.add_parser('set', help='Set a config value')
    set_parser.add_argument('key', help='Config key')
    set_parser.add_argument('value', help='Config value')
    
    config_sub.add_parser('show', help='Show current configuration')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'enqueue':
        enqueue_job(args)
    elif args.command == 'worker':
        if args.action == 'start':
            start_workers(args)
        elif args.action == 'stop':
            stop_workers(args)
        elif args.action == 'run':
            worker_loop()
        else:
            worker_parser.print_help()
    elif args.command == 'status':
        show_status(args)
    elif args.command == 'list':
        list_jobs(args)
    elif args.command == 'dlq':
        if args.action == 'list':
            dlq_list(args)
        elif args.action == 'retry':
            dlq_retry(args)
        else:
            dlq_parser.print_help()
    elif args.command == 'config':
        if args.action == 'set':
            config_set(args)
        elif args.action == 'show':
            config_show(args)
        else:
            config_parser.print_help()

if __name__ == '__main__':
    main()
