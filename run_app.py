#!/usr/bin/env python
"""
Entry point script for the HR Automation Workflow Flask app.
Handles proper path setup before importing the app.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import app

if __name__ == '__main__':
    # Run Flask development server
    app.run(debug=True, host='127.0.0.1', port=5000)
