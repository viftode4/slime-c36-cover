# C(36,6,2) covering: checks and search for 45 blocks

**Provenance of `rec46.txt`:** this 46-block file is byte-identical (sha1 `b1ab7db28e7100cea989f70e61fd73cbbe57f24e`) to `coverings/C_36_6_2_46.txt` in https://github.com/arhancanli/quantavane-covering-records. It is Quantavane's published cover, not a SLIME construction. SLIME did not find it. SLIME's own contribution here is the independent checker and the search for 45 blocks.

Check it:

    python3 check.py rec46.txt    # prints: blocks 46 uncovered 0

The checker is 17 lines and uses only the standard library. A cover is 46 blocks of size 6 on {1..36} that together contain all 630 pairs.

## Status of the 45-block search

- No 45-block cover found. Our best 45-block design leaves 3 pairs uncovered.
- An exact replacement search that drops 4 blocks from that design proved no replacement exists for the 639 choices that leave at most 41 pairs uncovered. Choices that leave more pairs uncovered were not checked.
- These are not lower bounds for C(36,6,2). They make no claim about 45.

Made by SLIME
