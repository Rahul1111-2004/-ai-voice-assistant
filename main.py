import sys
import os

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.main_gui import main

if __name__ == "__main__":
    main()
