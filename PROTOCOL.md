# Prospective protocol — Match Support Desk

Frozen after official archive verification, schema inspection and synthetic API preflight, before any real-image feature extraction or pair outcomes. No outcome-dependent dataset, seed or threshold selection. Prototype engine and reference differences are explicit.

## Intended cohort

Use the official IMC-PT2020 validation archive, not HPatches. Three scenes: sacre_coeur as calibration; st_peters_square and reichstag as held-out scenes. Provider co-visibility>=.1 determines eligible unordered pairs, consistent with the paper. From each scene choose48eligiblepairs by ascending SHA256('yi-support-20261216|scene|canonical_image_a|canonical_image_b'); deterministic lexicographic image order breaks hash ties. If fewer48eligiblepairs, retain all and record shortage. Do not replace based on failure rates or match counts. Input pair manifest, archive/raw image/calibration hashes and collector are committed before feature extraction.

Use the released image size (source long side<=1024) without extra resize/crop. No photo pixels are published without verified redistribution rights. Numeric geometry, calibrated camera matrices, hashes and derived match records are sufficient for the public inspector. Keep pseudo-groundtruth caveats and image-source attribution. No health/identity inference from people appearing in public photos.

## Planned reference pipeline

Pinned CPU OpenCV SIFT, feature cap2048, contrastThreshold.01, edgeThreshold10, sigma1.6; deterministic sort response descending then coordinates/scale/angle before cap. Standard orientations retained. RootSIFT: L1normalize descriptor then square-root, exact brute-force Euclidean NN in both directions; ratio.90 in both directions, intersection (mutual match+both ratio tests), no FLANN/no CNe. Table15RootSIFT/MAGSAC1.25px informs threshold; modern OpenCV USAC_MAGSAC is NOT identical to source's original MAGSAC implementation. Confidence.999999, maxiterations20000; fixed per-pair seed derived from pair ordinal. Normalize K-consistently; F->E=K2^T F K1, recoverPose on normalized inliers. No neural model or SfM reconstruction reproduction claimed.

Failure retention: missing/unreadable source file, zero descriptors, fewer8matches, invalid/rank failure F/E, recoverPose failure/insufficient cheirality all saved. F-inliers are estimator labels, not verified physical correspondences. Failed pose has infinite error represented as null+explicitfailure and remains wrong in all metrics/denominators. RelativeR=R2 R1^T; relativet=T2−Rrel T1. Angular error is max(rotation, sign-invariant translation-axis). AA thresholds1..10degrees and mAA10mean, with failure0accuracy.

## Candidate application-level extension

Fixed spatial gate: estimated pose exists, at least20F-inliers, and minimum convex-hull area of F-inliers in either image divided by image area>=.10. This is a review heuristic, not calibrated confidence or a new theorem. Same computed geometry, no GT/coview labels used at runtime.

Controls: accept all valid poses; count-only>=20; stronger count-only threshold>=20 matched as closely as possible to candidate calibration acceptance count, using only support counts, never pose error labels. Choose threshold among integers20..maxcalcount+1 by minimal absolute accepted-count difference, ties choose larger threshold. Freeze threshold after calibration support is collected and before any held-out results inspected. Held-out count and spatial coverages may differ; report both, do not claim equal test coverage.

Primary descriptive endpoint: difference in number of incorrect accepted held-out poses (spatial−matched-count), with correct accepted poses and acceptance fraction required alongside. Wrong means pose error>10degrees or failure. No useful improvement claim unless wrong accepts decrease and loss in correct accepts is<=5%ofallheldoutpairs; negative/zero outcomes retained. No binomial population CI across shared-image pairs or only two held-out scenes. Per-scene totals, pair-level joint outcomes and risk/coverage tables expose dependence and generalization limits. Secondary: all48calibration and96heldoutpairs baseline mAA10/AA10, association of counts/hull with true error, all gate decisions; no fitted predictive model or post-hoc threshold sweep promoted primary.

## Evidence and application

Independent oracle does not import collector helper: independently validates RootSIFT NN/ratiomutual matching on saved descriptors, pose error from saved R/t and pseudoGT, hull geometry and all policy decisions/calibrationthreshold/metrics. Camera projection/rotation/sign/degenerate fixtures and known geometries preflight; cloud reproduces matching/geometry using curated numeric input bundle, while private extraction reproduction remains a distinct check. Original failed outputs and amendments preserved.

Public app: real pair geometry explorer with image-space support diagrams, selected match/epipolar residuals, estimated versus pseudoGT pose error, source-derived unit labels, support decisions and useful review/export workflow. Source-only/actualstudy/privateextract boundaries explicit. Finite replay with reduced-motion option; plain-language summary and concise default sections. Native desktop/phone/tablet, 200% text, note/export/error/editor checks before publication. No Gmail/emails/forms/Slack/LinkedIn writes.

## Resolved input/API details before collection

Archive223567072bytes fully acquired and SHA256verified against our acquisition receipt. Three set_100 directories; provider new-vis-pairs/keys-th-0.1.npy Unicode arrays define eligibility. Canonicalize unordered pairs before fixed hash selection. All scenes provide48pairs:144total,48calibration/96heldout. Pair manifest records all selected raw/calibration/provider hashes. Use R/T matrices (the source pipeline's fields), not the separate q field; current data preprocessing may leave conventions different across fields. No additional depth/intermediate matching-score claim.

Pinned NumPy2.4.4,OpenCVheadless4.13.0.92,h5py3.15.1. Explicit SIFTpreciseupscaleFalse,3octavelayers; uint8descriptor storage only when exactfloatintegers within0..255, otherwise stop for an acquisition/implementation amendment before matching; no lossy quantization. OpenCLoff, oneOpenCVthread. USACparameters in PREFLIGHT.json:scoreMAGSAC,uniformsampling,sigma-localoptimization10iterations/sample14,gridneighbors,covariancepolisher3iterations,parallelFalse,1.25px,.999999confidence,20000iterations; per-pair seed20261216+ordinal. These are a modern reference variant, not the source's negative detector thresholds/original MAGSAC code.

recoverPose uses normalized F-inliers; valid requires at least5cheirality survivors and finite proper rotation/nonzero translation. Support is measured on the original F-inlier mask, not GT-filtered. Pose/matrix failures remain failures. AA implementation follows source histogram0..10:strict below1..9degrees and inclusive at10; mAA10mean of10cumulativebins. Primarywrongaccept is error>10degrees or failure.

Local raw extraction repetition is distinct from cloud reproduction of the curated numeric feature/matrix bundle. Numerical comparison bounds: identical IDs/matches/masks/policy decisions and counts; scalar/vector diagnostics absolute1e-6 in their declared units. Sign/scale-normalize F before comparisons. Preserve failures rather than widen tolerance to force matching results. Independent oracle validates pose errors via a different rotation/quaternion calculation, hull area via shoelace, exact NN/ratio decisions and all gates/counts. No inferential confidence interval over dependent pairs/twoheldoutscenes.
