#!/bin/sh
# hooks/setup.sh for an RTL debug task. Copy it to your task's hooks/setup.sh unchanged.
# Your files under task/ arrive in /app/data/task/; this puts them in /app/data, where the prompt, `make` and
# `make check` expect them, and removes the copy under task/.
set -e
cp -a /app/data/task/. /app/data/
rm -rf /app/data/task
