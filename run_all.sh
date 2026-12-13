#!/bin/sh
# Reproduce every number in results/results.md (50 runs, 10 per arm, in two parallel waves: about 2 hours on a laptop, about $5 of Claude Haiku 5.5)
# and results/transfer.md (run_carry.sh: 50 more runs on 60 new files, about 1 hour, about $5).
# Needs: a running Meko (`meko start`), ANTHROPIC_API_KEY, Python 3.10+ (standard library only).
set -e
cd "$(dirname "$0")"
python3 data/sample.py            # 60 applications from the public HMDA file (fixed seed)
mkdir -p results/runs results/logs
for arm in gate coldread; do
  for s in 1 2 3 4 5 6 7 8 9 10; do
    python3 -m coldread.run --arm $arm --seed $s > results/logs/${arm}_s$s.log 2>&1 &
  done
done
wait
for arm in baseline guide guide+coldread; do
  for s in 1 2 3 4 5 6 7 8 9 10; do
    python3 -m coldread.run --arm $arm --seed $s > results/logs/${arm}_s$s.log 2>&1 &
  done
done
wait
python3 -m coldread.reader_baselines --arm baseline --seed 1
python3 -m coldread.reader_baselines --arm coldread --seed 1
python3 -m coldread.report
python3 -m coldread.showcase --seed 1 --n 10
python3 -m coldread.site
sh run_carry.sh
