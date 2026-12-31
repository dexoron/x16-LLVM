#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from pros_sdk.build import build
build('--test-poison-bss' in sys.argv[1:])
