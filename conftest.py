import sys
import os

# Ensure the project root is on sys.path so `from src.x import y` works
# regardless of where pytest is invoked from.
sys.path.insert(0, os.path.dirname(__file__))
