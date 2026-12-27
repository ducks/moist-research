# When does gzip pay for itself?

2026-12-27 · Intel(R) Core(TM) i7-7700K CPU @ 4.20GHz · tmpfs · IPv4 loopback

One executable (1,433,176 B), one gzip tar (606,023 B). Each row compares 30 pairs. Negative differences favor gzip. Time includes transfer through observed exit. One-off also includes packaging. The rates are decimal Mbit/s caps on application bytes. See summary.csv for achieved throughput and unpaired time medians.

## Prepared archive

Cap (Mbit/s) | Gzip faster | Paired median (ms) | Q1 to Q3 (ms) | Range (ms)
---:|---:|---:|---:|---:
60 | 30/30 | -89.97 | -97.72 to -78.67 | -100.77 to -66.86
80 | 30/30 | -67.75 | -69.91 to -65.45 | -71.59 to -41.72
90 | 30/30 | -59.89 | -61.22 to -56.87 | -63.29 to -29.98
100 | 30/30 | -53.58 | -54.45 to -51.38 | -56.64 to -9.48
150 | 30/30 | -32.01 | -32.87 to -31.23 | -34.60 to -11.85
400 | 28/30 | -4.32 | -4.85 to -3.74 | -5.34 to +14.89
500 | 22/30 | -1.11 | -1.53 to -0.02 | -1.75 to +20.63
525 | 22/30 | -0.74 | -0.94 to -0.02 | -1.08 to +19.43
550 | 16/30 | -0.02 | -0.38 to +2.15 | -0.78 to +19.43
575 | 3/30 | +0.87 | +0.18 to +3.90 | -0.12 to +19.09
600 | 1/30 | +0.95 | +0.67 to +2.45 | -0.18 to +26.09
700 | 0/30 | +2.84 | +2.24 to +3.71 | +1.35 to +7.71
1000 | 0/30 | +5.25 | +5.10 to +5.64 | +3.98 to +13.57

Observed median crossover brackets in Mbit/s: 550–575.

## One-off transfer

Cap (Mbit/s) | Gzip faster | Paired median (ms) | Q1 to Q3 (ms) | Range (ms)
---:|---:|---:|---:|---:
60 | 28/30 | -22.60 | -33.30 to -14.50 | -39.29 to +23.50
80 | 22/30 | -4.37 | -8.02 to +1.13 | -11.85 to +31.65
90 | 5/30 | +6.76 | +2.85 to +11.81 | -2.51 to +40.08
100 | 0/30 | +12.58 | +8.81 to +18.81 | +3.78 to +107.64
150 | 0/30 | +30.87 | +26.56 to +35.94 | +23.55 to +96.44
400 | 0/30 | +57.87 | +55.57 to +62.64 | +53.29 to +101.83
500 | 0/30 | +59.59 | +57.39 to +66.68 | +55.95 to +112.15
525 | 0/30 | +61.71 | +58.66 to +66.76 | +57.18 to +177.95
550 | 0/30 | +61.23 | +59.22 to +65.27 | +57.03 to +124.82
575 | 0/30 | +63.02 | +60.39 to +66.87 | +57.85 to +138.38
600 | 0/30 | +61.82 | +59.72 to +70.94 | +58.12 to +124.39
700 | 0/30 | +62.68 | +61.31 to +69.28 | +59.94 to +97.36
1000 | 0/30 | +65.93 | +64.39 to +71.61 | +62.62 to +140.88

Observed median crossover brackets in Mbit/s: 80–90.

## Scope

780 measured launches, 26 smoke trials and 78 warm-ups. All passed. Rates were shuffled within each block. Interquartile bounds use linear interpolation at (n−1)p. Differences near zero can reverse within a block series. The test uses a fresh connected socket pair and charges no handshake, loss, physical network latency or stream decompression. Pacing and scheduler jitter are part of measured transfer time. These brackets apply to this executable, host and recipe.
