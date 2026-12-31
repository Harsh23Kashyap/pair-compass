# Pair Compass



[Study website](https://harsh23kashyap.github.io/pair-compass/)

A small PhotoTourism geometry study and pair-review desk related to Jin et al., *Image Matching Across Wide Baselines: From Paper to Practice* (2020), coauthored by Kwang Moo Yi.

The spatial-support rule failed its registered pilot criterion:48 wrong accepted poses versus33 for the calibration-matched count control on96 held-out pairs. It also accepted3 additional correct poses. Coverage differs on held-out scenes; read the counts together.

## Reproduce the saved numerical study

Use Python3.12 and `python -m pip install -r requirements.txt`, then:

```
python preflight.py
python check.py
python analyse.py
python check_projection.py
python study.py --split calibration --out repeat
python study.py --split heldout --out repeat
python check_repeat.py
python scripts/build_site.py
python -m http.server 4766 --directory _site
```

The public feature bundle contains184 released-image numerical feature records. It permits rerunning exact matching and pose estimation without downloading or redistributing the original photos. The independent check can take several minutes. Cloud matching reproducibility is separate from the local raw-image extraction recorded in `results/RAW_EXTRACTION_REPRODUCTION.json`. Raw photos/PDFs are excluded. See PROTOCOL.md, PAPER_NOTES.md, FINDINGS.md and NOTICE.md for method, limitations and attribution. The source paper is https://arxiv.org/abs/2003.01587v5 and dataset entry is https://www.cs.ubc.ca/~kmyi/imw2020/data.html.

The website is a diagnostic tool with saved outcomes, not a live image-upload solver or a deployment-safety certificate. Notes stay in your browser; exports include source IDs and cannot alter research results.

## Cross-platform limitation

First Linux run failed the frozen1e-6 numeric-repeat tolerance; the exact local repetition remains a local result. See PORTABILITY.md. The publication workflow retains that failure and also records a failed discrete gate:8mask changes,3correctness-label changes and1held-outspatial decision change. The publication pipeline independently validates both preserved sources and their source-bound audit before serving the saved study. It does not claim a successful cloud numerical reproduction.

Linux diagnostic: spatial38correct/49wrong versus count41 35correct/33wrong; original macOS spatial38correct/48wrong. Both fail the primary criterion. See cloud/PLATFORM_AUDIT.json; the maximum held-out pose-error difference was81.45°, so this is not treated as rounding alone.
