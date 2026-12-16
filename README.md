[![make.fun](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/muhammadaldy198/stop-paw-7466/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/muhammadaldy198/stop-paw-7466/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
Bounty: https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f

# Stop Paw

A golden retriever sits enthroned on a mountain of exploded cushion
fluff, eyes closed in smug serenity, one huge paw raised palm-out to
the viewer: stop, nothing happened here. Torn cushion flaps peel back
on both sides, springs pop out of the crater, stuffing is still
airborne, and the evidence is stuck to its head, nose, ear and chest.

Mechanism: the denial gesture itself is the gag, staged at maximum
size. No text, no props to read: dog, fluff, wrecked red sofa and the
palm-out paw all land at thumbnail size, which is how the pairwise
judge sees it.

Run: `python3 -P -s main.py` writes a 1024x1024 PNG to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
Pure standard library: own rasterizer (drawn at 2x, box-downscaled)
and PNG encoder, no Pillow or numpy, so it runs in the grader's bare
Python.

Tests: `python3 -m unittest test_entry.py -v`
