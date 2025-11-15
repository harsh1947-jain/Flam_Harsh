# QueueCTL - CLI Job Queue System

A background job queue system with worker processes, retry logic, and persistent storage.

## Overview

This project implements a production-ready job queue that handles background task execution with automatic retries and failure management. Built with Python (original) and Node.js (port) to demonstrate cross-platform compatibility.

## Project Structure

### Python Implementation
- `queuectl.py` - Main CLI entry point
- `database.py` - SQLite persistence layer
- `config.py` - Configuration management
- `worker.py` - Job execution engine
- `commands.py` - Command handlers
- `enqueue.py` - Job submission helper
- `run_tests.py` - Test suite
- `run_demo.py` - Feature demonstration

### Node.js Implementation (`queuectl-nodejs/`)
Complete port with same functionality using Node.js ecosystem.

## Quick Start

**Python:**
```bash
python enqueue.py job1 "echo Hello"
python queuectl.py worker start --count 2
python queuectl.py status
python queuectl.py worker stop
```

**Node.js:**
```bash
cd queuectl-nodejs
node enqueue.js job1 "echo Hello"
node queuectl.js worker start --count 2
node queuectl.js status
```

## Features

- Job enqueue with JSON specification
- Multiple concurrent worker processes
- Exponential backoff retry (configurable base and max retries)
- Dead Letter Queue for permanently failed jobs
- SQLite persistence across restarts
- Configuration management
- Worker process lifecycle management
- Job state tracking (pending → processing → completed/dead)

## Usage

### Enqueue Jobs
```bash
python enqueue.py <job_id> <command> [max_retries]
```

### Worker Management
```bash
python queuectl.py worker start --count 2  # Start workers
python queuectl.py worker stop              # Stop all workers
```

### Monitor Jobs
```bash
python queuectl.py status                   # View all jobs and workers
python queuectl.py list --state completed   # Filter by state
python queuectl.py dlq list                 # View failed jobs
python queuectl.py dlq retry <job_id>       # Retry failed job
```

### Configuration
```bash
python queuectl.py config set max-retries 5
python queuectl.py config set backoff-base 3
python queuectl.py config show
```

## Testing

```bash
# Python
python run_tests.py
python run_demo.py

# Node.js
cd queuectl-nodejs
node run_tests.js
node run_demo.js
```

## Design Decisions

**Modular Architecture**: Separated concerns into database, config, worker, and command layers for maintainability and testing.

**Process-based Workers**: Used subprocess instead of threading to avoid GIL limitations and enable true parallelism.

**Exponential Backoff**: Retry delays grow exponentially (2^attempts) to prevent overwhelming failing services.

**Persistent Storage**: SQLite ensures jobs survive crashes and restarts without external dependencies.

**Dead Letter Queue**: Failed jobs are preserved for inspection rather than silently dropped.

## Implementation Notes

- Workers poll database every 2 seconds for pending jobs
- Jobs have 4 states: pending, processing, completed, dead
- Configuration stored in `~/.queuectl/config.json`
- Database stored in `~/.queuectl/jobs.db`
- Worker PIDs tracked in `~/.queuectl/workers.pid`
