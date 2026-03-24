"""
app.py — Root entry point.
Loads .env then delegates to src/bot.py
"""

import sys
import os

# Load .env before anything else
from dotenv import load_dotenv
load_dotenv()

# Add src/ to path so imports in bot.py resolve cleanly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from bot import main

if __name__ == "__main__":
    main()
