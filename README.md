# Selecting five of fourteen in 32 comparators

MrBentheBuilder, Independent Researcher  
28 December 2026

A 32-comparator network attains [Oliveira's lower bound](https://arxiv.org/abs/2612.27521v1) for unordered selection of five out of fourteen. Its depth is 12. The same size is exact for nine out of fourteen by duality. Depth optimality is open here. See [the full note](Selectors.pdf) or [its typesetting source](Selectors.tex).

For the specific class P that pairs all available inputs and processes the minima in isolation, the optimum is 3n−9 for 13 through 22 inputs. The note also gives lower bounds beyond that interval. The unrestricted constructions for 20, 21 and 22 inputs have 51, 54 and 57 gates. No unrestricted optimum is inferred for them. This argument leaves the unrestricted 15-input minimum between 35 and 36.

## Check the constructions

Run from this directory with Python 3.10 or newer and assertions enabled. No external Python packages are needed.

    python3 verify.py
    python3 verify_selectors.py
    python3 extend.py

[All 15 gate lists](networks.txt) use zero-based wires. Each i:j sends the lower value to i and the higher to j. The targets are the last five wires, in any order. Disjoint gates may be scheduled together. The first 14-input list has 32 gates and is equivalent by commuting disjoint gates to the 12 printed layers. The 33-gate list satisfies the stronger class restriction.

The [main checker](verify.py) independently rebuilds the original thirteen lists from the suffix literals and compares the printed lists and control in the TeX file. It uses the [extension builder](extend.py) for the last two and separately checks their suffix and all binary inputs. It tests reflected duals on the last n−5 outputs. Compare with [verification.log](verification.log). The other two commands run the original generator and the extension separately. Only the explicit optional flag --write to extend.py writes a new list file.

## Reproduce the nine-wire lower bound

The [Rust search](frontier.rs) needs a recent stable Rust compiler. It tries both directions of every pair and uses only the rank bound and equality after permuting wires in a single layer.

    rustc -O frontier.rs -o frontier
    ./frontier 15 16

Expected decisions are false and true, respectively. See [frontier.log](frontier.log). A singleton always remains a singleton, so the first decision rules out every budget through 15.

The original [C++ checker](check_nine.cpp) uses a different pruning argument. With GNU C++17, run the following. The third line produces a separate temporary source for the positive control.

    g++ -O3 -std=c++17 check_nine.cpp -o check_nine
    ./check_nine
    python3 -c "from pathlib import Path as P; P('positive.cpp').write_text(P('check_nine.cpp').read_text().replace('dfs(s,15)','dfs(s,16)'))"
    g++ -O3 -std=c++17 positive.cpp -o positive
    ./positive

The [negative](cpp15.log) and [positive](cpp16.log) reference logs used MSVC with equivalent popcount and trailing-zero helpers for the two GNU builtins. Key counts can vary with tie ordering. The positive trace prints backwards and the default histogram begins at 15 even for the 16-gate control. The verifier checks the forward trace. Wires 4 through 8 receive all ones on 125 of the 126 five-sets. Both exceptional masks, 31 and 481, may be omitted in the lemma. Only 31 fails.

## Scope

[Tomar](https://doi.org/10.5281/zenodo.23801189) and Oliveira supply cited lower bounds. Their external certificates were not regenerated. The larger-input proof applies [dIHlHIb's first-exhaustion method](https://github.com/dIHlHIb/selection-networks/blob/99d5090ae3c6385ebd238767b9bd7334a9e0adb2/paper.tex) to paired maxima. The optional command `python3 top4.py` checks [fifteen finite obstructions](https://github.com/SiliconRaven/top-k-networks/blob/305a6eb98a9571ee44e6eddb5c26d8996b05fc14/paper/main.tex) by a separate row search. It does not check the full reduction or replay Lean. See [top4.log](top4.log). The main results do not rely on that optional premise.

The original search was described as AI-assisted simulated annealing. The discovery history was not independently verified. AI tools assisted the additional constructions, verification, writing, literature search and three independent AI reviews. There has been no human peer review in this project. No priority claim is made.

File hashes are in SHA256SUMS. To typeset the paper again, use `tectonic Selectors.tex` in a working copy. Typesetting metadata may differ.
