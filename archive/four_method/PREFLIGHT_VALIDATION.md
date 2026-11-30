# Pre-evaluation validation

Completed before writing the final freeze manifest and before processing any
evaluation seeds:

| Suite | Result |
| --- | --- |
| Existing SLWE + Skipping harness | 14 passed |
| Existing Hammer–Yazidi implementation | 14 passed |
| New benchmark / ALM adapter / pairing checks | 8 passed |

The benchmark integration tests use development seed **1123 only**, for clean and
noisy smoke checks. They do not use any of the 30 final evaluation seeds. Additional
ALM unit tests use explicit deterministic category sequences. No original ALM test
suite or source documentation was found locally; the full original paper was
retrieved to establish the multinomial parameters.

New validation covers population moving moments against batch calculations,
paper retention/observation-weight conversion, unchanged original ALM behavior
under instrumentation, development/evaluation separation, freeze-before-generation
and tamper rejection, true-only preservation under noise, guaranteed flips of
flagged labels, sample SD/IQR aggregation, actual input consumption for all methods,
aligned shared metrics, and skipping/HY numerical oracles.

The original estimator, generator and metric source files remain unchanged.
Per-evaluation numerical checks and retained raw exceptions/roundoff flags are
recorded separately in the output `validation.json`. No probability normalization
or clipping was added. Matplotlib emitted a harmless font-cache permission warning
in the sandbox while the existing HY figure-export test passed.
