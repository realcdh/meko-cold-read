#!/bin/sh
# Memory carryover test: 60 new HMDA files (VT23-101..160) the first 60 never overlap with.
# carry / guide+carry start from the collective memory that Cold Read run k promoted on files 1-60;
# coldread / guide+coldread / guide start empty. 50 runs, 10 per arm, three parallel waves.
set -e
cd "$(dirname "$0")"
python3 data/sample.py --holdout
OUT=results/runs_holdout
mkdir -p $OUT results/logs
for s in 1 2 3 4 5 6 7 8 9 10; do
  python3 -m coldread.run --arm carry --seed $s --apps data/applications_holdout.jsonl --out $OUT \
    --carry-from results/runs/coldread_s$s.jsonl > results/logs/h_carry_s$s.log 2>&1 &
  python3 -m coldread.run --arm coldread --seed $s --apps data/applications_holdout.jsonl --out $OUT \
    > results/logs/h_coldread_s$s.log 2>&1 &
done
wait
for s in 1 2 3 4 5 6 7 8 9 10; do
  python3 -m coldread.run --arm guide+carry --seed $s --apps data/applications_holdout.jsonl --out $OUT \
    --carry-from results/runs/guide+coldread_s$s.jsonl > results/logs/h_guide+carry_s$s.log 2>&1 &
  python3 -m coldread.run --arm guide --seed $s --apps data/applications_holdout.jsonl --out $OUT \
    > results/logs/h_guide_s$s.log 2>&1 &
done
wait
for s in 1 2 3 4 5 6 7 8 9 10; do
  python3 -m coldread.run --arm guide+coldread --seed $s --apps data/applications_holdout.jsonl --out $OUT \
    > results/logs/h_guide+coldread_s$s.log 2>&1 &
done
wait
python3 -m coldread.transfer
