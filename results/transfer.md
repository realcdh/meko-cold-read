# Memory carried between runs

60 new HMDA files (VT23-101..160, the next rows of the same seeded shuffle; none overlaps the first 60).
The carry arms start a fresh Meko datapack with the collective memory that run k promoted on files 1-60
(`memory_add` + `memory_promote`), then learn on as usual. Same model, gate, reader and scoring as results.md.

| Arm | Runs | First try, files 1-12 | First try, all | Files 1-20 | 21-40 | 41-60 | Released, unexplained | Held for a human | Rules at start | New rules promoted / folded in | Words |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Cold Read, empty memory | 10 | 73.3% | 68.0% | 64.0% | 70.5% | 69.5% | 0.0% | 11.3 | 0 | 3.6 / 4.6 | 740 |
| Cold Read, memory carried from an earlier run | 10 | 72.5% | 71.8% | 69.0% | 79.5% | 67.0% | 0.0% | 9.2 | 4.1 | 1.2 / 6.2 | 771 |
| Hand-written style guide | 10 | 76.7% | 72.2% | 72.5% | 74.5% | 69.5% | 27.8% | 0.0 | 0 | 0.0 / 0.0 | 484 |
| Style guide + Cold Read, empty memory | 10 | 72.5% | 75.0% | 67.0% | 81.0% | 77.0% | 0.0% | 7.8 | 0 | 2.6 / 4.0 | 510 |
| Style guide + Cold Read, memory carried | 10 | 80.0% | 73.2% | 72.5% | 75.0% | 72.0% | 0.0% | 8.5 | 2.7 | 0.1 / 6.9 | 502 |

Differences (mean over runs, 95% bootstrap interval over runs):

| Comparison | Measure | Difference | 95% interval |
|---|---|---|---|
| Cold Read, memory carried from an earlier run vs Cold Read, empty memory | First-try pass, files 1-12 of the new set | -0.8 pts | -12.5 to +10.0 |
| Cold Read, memory carried from an earlier run vs Cold Read, empty memory | First-try pass, all 60 new files | +3.8 pts | -1.7 to +9.8 |
| Cold Read, memory carried from an earlier run vs Cold Read, empty memory | Files held for a human, per run of 60 | -2.1 files | -4.8 to +0.7 |
| Style guide + Cold Read, memory carried vs Style guide + Cold Read, empty memory | First-try pass, all 60 new files | -1.8 pts | -6.5 to +3.3 |
| Style guide + Cold Read, memory carried vs Style guide + Cold Read, empty memory | First-try pass, files 1-12 of the new set | +7.5 pts | -2.5 to +18.3 |
| Style guide + Cold Read, memory carried vs Style guide + Cold Read, empty memory | Files held for a human, per run of 60 | +0.7 files | -1.5 to +3.1 |
| Cold Read, memory carried from an earlier run vs Hand-written style guide | First-try pass, files 1-12 of the new set | -4.2 pts | -15.0 to +5.8 |
| Cold Read, memory carried from an earlier run vs Hand-written style guide | First-try pass, all 60 new files | -0.3 pts | -5.5 to +5.0 |
| Style guide + Cold Read, memory carried vs Hand-written style guide | First-try pass, all 60 new files | +1.0 pts | -3.7 to +5.8 |
| Style guide + Cold Read, memory carried vs Hand-written style guide | First-try pass, files 1-12 of the new set | +3.3 pts | -5.0 to +11.7 |
| Style guide + Cold Read, memory carried vs Cold Read, memory carried from an earlier run | First-try pass, all 60 new files | +1.3 pts | -4.2 to +6.8 |
