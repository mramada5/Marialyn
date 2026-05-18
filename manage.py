#!/usr/bin/env python
"""Root-level Django management wrapper for the tutoring_system project."""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / 'tutoring_system'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tutoring_system.settings')

from django.core.management import execute_from_command_line

if __name__ == '__main__':
    execute_from_command_line(sys.argv)
