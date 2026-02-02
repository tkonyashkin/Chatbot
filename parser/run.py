#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from src.program_parser import parse_all, VERSION

parser = argparse.ArgumentParser()
parser.add_argument('--config', '-c', default='config/programs_moscow.json')
parser.add_argument('--output', '-o', default='data/moscow')
parser.add_argument('--limit', '-l', type=int)
parser.add_argument('--year', '-y', type=int, default=2025)
args = parser.parse_args()

if not Path(args.config).exists():
    print(f"Config not found: {args.config}")
    sys.exit(1)

print(f"HSE Parser v{VERSION}")
print(f"Config: {args.config}")
print(f"Output: {args.output}")
print(f"Year: {args.year}")
print()

parse_all(args.config, args.output, args.limit, args.year)
