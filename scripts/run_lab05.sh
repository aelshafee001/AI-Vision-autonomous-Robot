#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."
source lab05env/bin/activate
python3 src/robot_lab05_autonomous_bottle.py
