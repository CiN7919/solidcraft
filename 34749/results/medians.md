Medians of 3 alternating runs per build (release CLIs; builds at Idle on CPUs 16-31, the runs at High on CPUs 0-15). The time is the whole command, the import included.

| case | main fb44228194 | 0.52.0 | this PR 14750be4ed |
|---|---|---|---|
| dome_end_0.5 | 4.6 s, 20,904.8 mm³ | 11.5 s, refused | 5.3 s, 20,904.8 mm³ |
| dome_end_1 | 4.2 s, refused | 12.7 s, refused | 4.2 s, 41,392.2 mm³ |
| dome_end_2 | 4.3 s, refused | 13.3 s, refused | 4.4 s, 81,123.1 mm³ |
| dome_side_0.5 | 4.3 s, 14,382.3 mm³ | 31.1 s, refused | 4.6 s, 14,382.3 mm³ |
| dome_side_1 | 6.7 s, refused | 36.9 s, refused | 4.2 s, 28,507.9 mm³ |
| dome_side_2 | 6.4 s, refused | 42.5 s, refused | 4.2 s, 55,997.5 mm³ |
| dome_start_0.5 | 3.3 s, refused | 11.1 s, refused | 4.9 s, 21,262.6 mm³ |
| dome_start_1 | 3.4 s, refused | 12.4 s, refused | 4.3 s, 42,082.2 mm³ |
| dome_start_2 | 4.0 s, 82,402.0 mm³ | 13.3 s, refused | 4.2 s, 82,402.0 mm³ |
| loft_1 | 1.6 s, 17,226.0 mm³ | 10.3 s, refused | 1.5 s, 17,226.0 mm³ |
| loft_2 | 1.4 s, 33,485.6 mm³ | 11.4 s, refused | 1.3 s, 33,485.6 mm³ |
| loft_2.5 | 4.2 s, refused | 10.8 s, refused | 3.8 s, 41,260.3 mm³ |
| loft_3 | 4.3 s, refused | 3.2 s, refused | 4.0 s, 48,802.1 mm³ |
| loft_3.5 | 5.3 s, refused | 4.2 s, refused | 11.2 s, 56,114.1 mm³ |
| loft_3.8 | 5.7 s, refused | 4.6 s, refused | 8.5 s, 60,392.2 mm³ |
| loft_30 | 12.9 s, refused | 2.5 s, refused | 12.7 s, refused |
| loft_4 | 4.5 s, refused | 3.7 s, refused | 11.7 s, 63,199.2 mm³ |
| loft_4.5 | 9.3 s, refused | 4.1 s, refused | 15.1 s, 70,062.2 mm³ |
| loft_5 | 6.9 s, refused | 4.3 s, refused | 15.8 s, refused |
| tk_2 | 1.4 s, 33,485.6 mm³ | 11.2 s, refused | 1.3 s, 33,485.6 mm³ |
| tk_2.5 | 4.2 s, refused | 10.9 s, refused | 4.4 s, 41,260.3 mm³ |
| tk_3 | 4.3 s, refused | 3.2 s, refused | 4.8 s, 48,802.1 mm³ |
| tk_3.5 | 5.0 s, refused | 3.7 s, refused | 15.8 s, refused |
| tk_4 | 4.6 s, refused | 3.8 s, refused | 13.2 s, 63,199.2 mm³ |
