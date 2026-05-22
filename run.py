"""PyInstaller entry point — calls src.__main__.main()."""

import sys

from src.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
