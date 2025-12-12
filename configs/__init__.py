"""Configuration management"""

import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_simulation_config(config: Dict[str, Any], sim_name: str) -> Dict[str, Any]:
    """Get configuration for a specific simulation"""
    return config.get(sim_name, {})

