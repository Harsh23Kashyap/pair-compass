# Cross-platform failure retained

First cloud run49831116758 at a19b23fdd2e4ec5ffd6c7604ff639b97cd2f2eb2 failed the registered1e-6 absolute numerical-repeat tolerance. The first reported mismatch was calibration pair0 rotation:0.3278430177081991° locally versus0.3278364023469919° on Linux, difference6.615361207218395e-6°. Both original and fresh independent geometry checkers passed before that comparison. The frozen checker, tolerance, first outputs and scientific seals are unchanged.

The subsequent release audit is explicitly post-failure: require every nonfloat value to remain exact (including match IDs, masks, failures and policy decisions), and require all1..10° accuracy bins for rotation/translation/max error to remain unchanged. Report every float comparison and count violations of the ORIGINAL tolerance. This audit can permit publication of the saved diagnostic while numeric-repeat status remains failed. It cannot establish numerical reproducibility or retune scientific thresholds. Cloud artifacts retain fresh collections and PORTABILITY.json; no original saved outcome is replaced.

## Terminal diagnostic

The separate discrete gate FAILED on run49831584665 too. Across144pairs,8inlier masks and3 correctness labels changed. One held-out spatial decision changed; maximum held-out pose-error difference81.45435968480476°. Original matching sets remained exact. Local spatial counts38correct/48wrong became38correct/49wrong on Linux; count41 remained35correct/33wrong held-out. Both platforms fail the scientific usefulness criterion. These are broader solver differences, not merely rounding. cloud/ retains the full saved Linux records and independent checker receipt; PLATFORM_AUDIT.json is recomputable.

Publication now validates the preserved original and Linux numerical sources independently, seals, projection and audit. A successful publication workflow means a checked saved-evidence website, NOT successful cross-platform reproduction. The original experimental workflows and both failed gates remain available; no repeated solver tuning is performed.
