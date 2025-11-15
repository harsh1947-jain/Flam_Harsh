"""
Database layer for QueueCTL
Handles all SQLite operations for job persistence
"""

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path.home() / '.queuectl' / 'jobs.db'

class Database:
    def __init__(self):
        DB_PATH.parent.mkdir(exist_ok=True)
        self.conn = sqlite3.connect(str(DB_PATH))
        self.conn.row_factory = sqlite3.Row
        self._init_tables()
    
    def _init_tables(self):
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                command TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER DEFAULT 0,
                max_retries INTEGER DEFAULT 3,
                created_at TEXT NOT NULL
            )
        ''')
        self.conn.commit()
    
    def add_job(self, job_data):
        now = datetime.now().isoformat()
        
        self.conn.execute('''
            INSERT INTO jobs (id, command, state, max_retries, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (job_data['id'], job_data['command'], 'pending', 
            job_data.get('max_retries', 3), now))
        self.conn.commit()
    
    def get_job(self, job_id):
        cursor = self.conn.execute('SELECT * FROM jobs WHERE id = ?', (job_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_job(self, job_id, updates):
        set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [job_id]
        self.conn.execute(f'UPDATE jobs SET {set_clause} WHERE id = ?', values)
        self.conn.commit()
    
    def list_jobs(self, state=None):
        if state:
            cursor = self.conn.execute('SELECT * FROM jobs WHERE state = ? ORDER BY created_at', (state,))
        else:
            cursor = self.conn.execute('SELECT * FROM jobs ORDER BY created_at')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_pending_job(self):
        cursor = self.conn.execute('''
            SELECT * FROM jobs 
            WHERE state = 'pending'
            ORDER BY created_at 
            LIMIT 1
        ''')
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_status(self):
        cursor = self.conn.execute('''
            SELECT state, COUNT(*) as count 
            FROM jobs 
            GROUP BY state
        ''')
        return {row['state']: row['count'] for row in cursor.fetchall()}
    
    def close(self):
        self.conn.close()
