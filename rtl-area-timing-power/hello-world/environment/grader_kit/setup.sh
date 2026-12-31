#!/bin/sh
# hooks/setup.sh for an RTL area, timing and power task. Copy it to your task's hooks/setup.sh unchanged.
# Your files under task/ arrive in /app/data/task/; this puts them in /app/data, where the prompt, `make` and
# `make ppa` expect them, beside the kit's /app/data/ppa/ppa_flow.py, and removes the copy under task/.
set -e
cp -a /app/data/task/. /app/data/
rm -rf /app/data/task
