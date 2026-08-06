#!/usr/bin/env python3
"""
Wrapper to maintain backward compatibility with original 'import sys.py' entrypoint.
Calls the newly upgraded, highly-functional Jarvis engine.
"""

import sys
import jarvis

if __name__ == '__main__':
    jarvis.main()
