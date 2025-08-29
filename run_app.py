#!/usr/bin/env python3
"""
PDF RAG Assistant - Application Runner

This script properly sets up the Python path and runs the Streamlit application.
Use this instead of running src/app.py directly.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(current_dir))

# Set the working directory to the project root
os.chdir(current_dir)

if __name__ == "__main__":
    import streamlit.web.cli as stcli
    import streamlit as st
    
    # Run the Streamlit app
    sys.argv = ["streamlit", "run", "src/app.py"]
    stcli.main()