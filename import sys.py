#!/usr/bin/env python3
"""
Wrapper to maintain backward compatibility with original 'import sys.py' entrypoint.
Allows running in standard CLI mode or launching the Web Desktop mode with '--web'.
"""

import sys
import jarvis

if __name__ == '__main__':
    # Forward command line arguments to the core engine
    jarvis.main()
