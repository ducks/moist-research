# How many deliveries pay for one archive?

2026-12-27 · Intel(R) Core(TM) i7-7700K CPU @ 4.20GHz · tmpfs · paced TCP loopback

Pack once and serve fresh recipients in sequence. Each difference is total gzip time through recipient N minus total raw time through recipient N. Negative values favor gzip. All times in milliseconds. See summary.csv for cumulative time medians by method.

Cap (Mbit/s) | Recipients | Gzip wins | Median difference | Q1 to Q3 | Range
---:|---:|---:|---:|---:|---:
100 | 1 | 0/30 | +8.64 | +6.54 to +12.33 | +3.96 to +40.46
100 | 2 | 30/30 | -41.60 | -46.33 to -31.78 | -51.29 to -8.73
100 | 3 | 30/30 | -94.70 | -100.83 to -73.70 | -105.38 to -57.44
150 | 1 | 0/30 | +29.79 | +27.94 to +32.31 | +26.04 to +57.23
150 | 2 | 17/30 | -1.32 | -3.32 to +8.22 | -6.62 to +28.84
150 | 3 | 28/30 | -30.47 | -35.01 to -16.61 | -40.34 to +1.51
150 | 4 | 30/30 | -60.87 | -66.98 to -43.63 | -73.92 to -25.93
250 | 1 | 0/30 | +48.01 | +46.09 to +51.37 | +43.40 to +77.54
250 | 2 | 0/30 | +33.77 | +31.45 to +37.94 | +27.39 to +79.55
250 | 3 | 0/30 | +19.59 | +16.55 to +26.10 | +10.53 to +65.75
250 | 4 | 4/30 | +5.66 | +1.90 to +11.93 | -6.01 to +51.99
250 | 5 | 22/30 | -8.56 | -12.52 to -0.68 | -21.50 to +38.72
250 | 6 | 24/30 | -22.78 | -26.84 to -13.21 | -37.51 to +25.01
500 | 1 | 0/30 | +60.83 | +58.65 to +62.54 | +57.00 to +95.59
500 | 2 | 0/30 | +60.08 | +57.36 to +63.48 | +55.59 to +97.27
500 | 3 | 0/30 | +59.32 | +55.99 to +63.76 | +54.10 to +94.31
500 | 4 | 0/30 | +58.31 | +54.31 to +64.78 | +52.46 to +95.91
500 | 5 | 0/30 | +57.27 | +53.64 to +64.31 | +49.82 to +100.44
500 | 6 | 0/30 | +56.60 | +53.00 to +63.46 | +47.21 to +108.34

## Recipient counts with a lower median paired time for gzip

- 100 Mbit/s • 2, 3
- 150 Mbit/s • 2, 3, 4
- 250 Mbit/s • 5, 6
- 500 Mbit/s • none through 6

Each comparison uses 30 randomized pairs. Counts share recipients within a batch. Quartiles use linear interpolation at (n−1)p. The 1,140 measured launches exclude 152 smoke and warm-up launches. All passed. This measures sequential delivery on one warm machine with preconnected sockets. Parallel downloads, physical networks and latency could change the result.
