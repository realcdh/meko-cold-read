#!/bin/sh
# Reproduce every number in results/results.md (15 runs in parallel: about 40 minutes on a laptop, about $1.50 of Claude Haiku 5.5).
# Needs: a running Meko (`meko start`), ANTHROPIC_API_KEY, Python 3.10+ (standard library only).
set -e
cd "$(dirname "$0")"
python3 data/sample.py            # 60 applications from the public HMDA file (fixed seed)
mkdir -p results/runs results/logs
for arm in baseline guide gate coldread guide+coldread; do
  for s in 1 2 3; do
    python3 -m coldread.run --arm $arm --seed $s > results/logs/${arm}_s$s.log 2>&1 &
  done
done
wait
python3 -m coldread.reader_baselines --arm baseline --seed 1
python3 -m coldread.reader_baselines --arm coldread --seed 1
python3 -m coldread.report
python3 -m coldread.showcase --seed 1 --n 10
python3 -m coldread.site
