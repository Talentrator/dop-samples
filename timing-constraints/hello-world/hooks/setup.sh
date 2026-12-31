#!/bin/sh
# The files under task/ arrive in /app/data/task; the block belongs in /app/pwm.
set -e
mkdir -p /app/pwm/constraints
cp -a /app/data/task/. /app/pwm/
rm -rf /app/data/task
