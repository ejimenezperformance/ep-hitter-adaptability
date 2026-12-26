# Pre-registration (pilot decision rule)

Written before the pilot was run (2026-12-26). Kept word for word from the pilot's `RULE.md`.

> GO if the hitter's velocity-adaptation cost (whiff on swings at offspeed after a pitch 8+ mph faster,
> minus whiff on swings at the same pitch class after a pitch within 3 mph) has year-to-year r >= 0.30
> with a 95% CI excluding 0. Otherwise NO-GO. Benchmark: same reliability for plain whiff% on offspeed.

The mirror case (fastballs after a pitch 8+ mph slower vs fastballs after a pitch within 3 mph) was run with the same rule.

## Checks added after the pilot (before closing the line)
Suggested in review after the NO-GO result, run once each:
1. Sample-size sensitivity: split-half reliability among hitters with 60+ swings per condition per half.
2. Matched-sample benchmark: split-half reliability of plain whiff% with the same hitters and the same number of swings.
3. Bootstrap CIs over hitters for the year-to-year correlations.
4. True-skill variance: observed variance of the cost minus binomial sampling variance (the quantity hierarchical shrinkage would act on).
