# Kwang Moo Yi — source reading and experiment direction

## Identity

UBC CS official profile https://www.cs.ubc.ca/people/kwang-moo-yi lists Associate Professor, kmyi@cs.ubc.ca; personal page confirms promotion with tenure1July2026. Checked16December2026. No normalized name/email match in owner-supplied original294 or prior205 campaign records. This is a local-record exclusion check, not a Gmail search. No outreach or advising availability inferred.

## Primary paper — complete reading

Yuhe Jin, Dmytro Mishkin, Anastasiia Mishchuk, Jiri Matas, Pascal Fua, Kwang Moo Yi and Eduard Trulls. *Image Matching Across Wide Baselines: From Paper to Practice*, arXiv2003.01587v5,11Feb2021. All27pages/1996layoutlines, Sections1–8, all31figures, all15tables and123references read. Raster pages1,3–8,10–25 checked for every figure/table, including qualitative correspondence and SfM coverage plates. The final reference extraction was reread in a bounded overlapping pass after a combined licence output was truncated. PDF xref reconstruction warning did not prevent27page extraction/rasterization; preserve rawPDFhash/acquisition receipt.

Core claim: evaluate downstream camera pose, not only keypoint repeatability, match counts or descriptor proxy scores. Hyperparameters are pipeline-dependent. Source introduces25phototourism landmarks, roughly30kregisteredimages, pseudo-groundtruth poses from large COLMAP reconstructions and depth for intermediate metrics. It explicitly warns that HPatches/Oxford planar homographies and illumination-only changes do not represent general wide-baseline pose estimation. Therefore an HPatches homography experiment is NOT substituted for the intended PhotoTourism task.

Paper pipeline: up to8k or2048features/image; exact or approximate NN matching; Lowe ratio; bidirectional both/intersection or either/union; optional CNe filtering; F estimation followed by E=K2^T F K1 and recoverPose, or multiview COLMAP. Stereo default eligibility is co-visibility>=.1. Error=max(rotation-angle error, translation-axis angle error); source code is sign-invariant for translation. mAA10 is the mean of cumulative1..10degree bins in the reference implementation, not average precision. Source groundtruth is approximate, not a measured metric-scale trajectory; failures must remain in the denominator.

### Details that matter for implementation

- Ratio test and RANSAC threshold depend on feature and budget. Table15 at2048features gives RootSIFT ratio.90 and MAGSAC1.25px; SIFT ratio.90 and MAGSAC2px. Source uses original MAGSAC implementation, not modern OpenCV USAC_MAGSAC, so a modern port is a reference variant, not byte-equivalent source reproduction.
- Source fixes confidence.999999, matching budget/iterations rather than a literal cross-machine wall-clock cutoff. Source8kMAGSAC iterations10k validation; test budget doubled. Our computational/time claims must be local and explicit.
- Count and inlier ratio can be misleading: R2D2 returns many purported inliers but lower pose mAA; qualitative figures show both correct spatially spread support and wrong or concentrated matches. Geometry-review abstention is a useful extension to test, not a guaranteed improvement.
- FLANN loses1%relative for RootSIFT and up to18%forD2Net in source; do not silently replace exactmatching with approximate search while attributing identical settings to the paper.
- Low-budget2k differs from8k, including rankings. Source reprojection/matching-score thresholds and noisy depth are not exact per-pixel truth. Avoid calling an epipolar residual a verified physical correspondence.
- Upright++ fills duplicate-orientation gaps; simply setting orientation0withoutbudget refill is not equivalent. CLAHE usually gives little benefit or harms learned features. No invented contrast enhancement gain.
- Source Table14 caption calls η maximum iterations, but body/table makeηtheinlierthreshold andΓiterations. Keep quantities explicit.

## Source code read

Author repository pinned d6953b32e07e3545ebd50ae52887cc7c91e433a1. Apache2LICENSE.txt read. utils/load_helper.py read to EOF; utils/eval_helper.py lines1–150 (pose errors/recoverPose); utils/pack_helper.py lines250–320 (mAA bins); utils/stereo_helper.py selected pipeline/pose sections. Rest of repository NOT claimed read or executed. Own implementation will retain attribution if adapting source formulas; no upstream scripts run yet.

## Actual dataset acquisition

Official author data page https://www.cs.ubc.ca/~kmyi/imw2020/data.html links public validation archive223567072bytes, LastModified1Oct2020. Contains sacre_coeur, st_peters_square, reichstag per current page; current training/test releases differ from paper-era split and removed inconsistent scenes. The validation archive is downloading in owned acquisition.log; no pixels decoded, features extracted or pose outcomes scored. No full acquisition/checksum claim until terminal.

HPatches metadata/README/license/references were inspected as an alternative, not selected: cardMIT and a mix of source sequences; no claim that its licence covers unrelated PhotoTourism images. The intended public app can render numerical match geometry without redistributing uncertain raw photo rights. Original photo credits/terms remain distinct from Apache code licence.

## Proposed extension — awaiting a frozen protocol

Test whether a simple spatial-support review gate catches inaccurate poses that survive an inlier-count gate, with a stronger count-only control matched on calibration acceptance. Use genuine PhotoTourism pairs and pose labels, not synthetic image warps. Preserve pose failures and negative results, report acceptance/false accepts/correct accepts together; no novel uncertainty theorem or population safety guarantee. A source-bound matching/geometry review desk can expose inlier support, estimated epipolar geometry, pseudo-groundtruth pose error and review/export. Never treat F-inliers as guaranteed real correspondences.

Additional source reading before real extraction: compute_feature.py lines1–135, compute_model.py lines1–125, methods/local_feature/sift.py and methods/geom_models/geom_cv2.py toEOF. Original low-threshold SIFT uses extremely negative detector thresholds, unlike the planned modern variant's explicitly fixed.01/10. This remains a declared implementation difference, not a faithful full source-baseline reproduction. Core SIFT orientation retention and bidirectional ratio semantics remain explicit. No original repository execution performed.
