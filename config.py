"""
Configuration management for QueueCTL
Handles loading and saving configuration settings
"""

import json
from pathlib import Path

CONFIG_PATH = Path.home() / '.queuectl' / 'config.json'

DEFAULT_CONFIG = {
    'max_retries': 3,
    'backoff_base': 2
}

def load_config():
    CONFIG_PATH.parent.mkdir(exist_ok=True)
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG.copy()

def save_config(config):
    CONFIG_PATH.parent.mkdir(exist_ok=True)
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)

def calculate_backoff(attempts):
    config = load_config()
    return config['backoff_base'] ** attempts
