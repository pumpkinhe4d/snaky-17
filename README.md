# Snaky in 17 Maker moves

**Alex "pumpkinhe4d" Lipkinz**, with assistance from **OpenAI Codex**.

On the infinite square grid, Maker can force a Snaky by the **17th Maker move** against every legal sequence of Breaker replies. A Snaky consists of four cells in a row and two cells in the adjacent row, with one beside the end of the four and the other extending one cell past that end. Rotations and reflections count. The strategy establishes an upper bound. Whether Maker can always win in 16 moves remains open.

**Verification status.** Independent programs checked the complete strategy certificate. The repository includes Lean sources for `Race.bound : BigOSpeedrun.Snaky.Bound 17`. At the time this package was prepared, the 17-move sources had not been run through the Lean kernel or submitted to the Big O Speedrun verifier.

## The critical opening

Alex suggested testing **J13** as Maker's fifth move in the difficult opening. Codex searched the continuations, assembled the resulting strategy certificate, and prepared the Lean sources and computational checks. The table shows the sequence that closed the search in one orientation.

| Turn | Maker | Breaker |
|---|---|---|
| 1 | K11 | L11 |
| 2 | K10 | K9 |
| 3 | H11 | I11 |
| 4 | H10 | H9 |
| 5 | **J13** | K13 |
| 6 | H13 | H12 |
| 7 | G13 | I13 |
| 8 | **F13** | Any legal reply |

After F13, the certificate covers every Breaker reply within the remaining nine Maker moves. It also covers deviations on earlier turns.

## What was checked

The certificate in [strategy.txt](strategy.txt) contains 10,802 strategy cards. Starting at card 10801 with an empty board, the checker verifies 1,949 terminal cards and 111,289 transitions. Each terminal card contains a Snaky. On every other card, each legal Breaker reply leads to a card with a smaller bound on the number of remaining Maker moves. The starting card has bound 17.

The starting card uses 303 cells that fit inside a 21 × 21 square. Each card includes a continuation for any Breaker move outside its listed cells. That continuation also covers moves arbitrarily far beyond the square, so the bound applies on the infinite grid.

The generated Lean sources contain 22 data files and 202 groups of cards. Splitting the larger checks produced 344 proof modules using `decide +kernel`. A separate Node.js audit decoded the generated Lean data and matched all 1,164,667 integer tokens, all 202 subtrees, and the root against the certificate. The local import graph contains 379 modules reachable from `Submission.lean`.

The [challenge statement](Submission/SnakyStatement.lean) and dependency manifest match the pinned verifier versions byte for byte. As a regression test, the generator also reproduced all 78 generated Lean files from the previously accepted 18-move result, with matching Git blob hashes.

## Reproduce the checks

Run the following commands from the repository root, alongside `lakefile.toml`. The first three require Python 3.10 or later with assertions enabled (omit `-O`). The fourth requires Node.js 18 or later. These checks use no third-party packages.

```sh
python tools/preflight.py
python tools/check_cards.py strategy.txt
python tools/test_historical.py
node tools/audit-data.mjs
```

The generated `.lean` files are included. To regenerate them, run `python tools/generate.py`. A Lean build can use the included files directly.

### Build and audit with Lean

The project pins **Lean 4.34.1** in [lean-toolchain](lean-toolchain) and **Mathlib commit `d13f23b723b8a846827a245b89c10fc7d3f11612`** in [lake-manifest.json](lake-manifest.json). With Elan, Git, Bash, and GNU coreutils installed, run the following commands.

```sh
lean --version
lake exe cache get
bash verify.sh
```

The first dependency download requires network access. If the pinned toolchain and dependencies are already available, `bash verify.sh` is sufficient. The script checks the file hashes, builds `Submission`, and runs [Audit.lean](Audit.lean). The audit checks the exact theorem type and allows only `propext`, `Quot.sound`, and `Classical.choice`. Build time and peak memory for this 17-move package have not been measured.

## Big O Speedrun submission

For official verification, keep [Submission.lean](Submission.lean) at the root of a public GitHub repository and the other Lean modules under [Submission/](Submission/). Open a [Lean submission issue](https://github.com/bigospeedrun/verifier/issues/new?template=lean-submission.yml) with these four fields.

| Field | Value |
|---|---|
| Problem | `snaky` |
| Repository URL | HTTPS URL of the public GitHub repository containing these sources |
| Commit SHA | Full 40-character Git commit SHA for the revision to verify |
| Bound | `17` |

The SHA-256 of `strategy.txt` is `8be01735ef6b4afb99ca9488f898090b805612fe06526f1871f8dd8320e6cee3`. Use it to check the downloaded certificate. The submission form takes the Git commit SHA.

## Prior work and credits

- [Nándor Sieben's Snaky strategies](https://github.com/nandorsieben/Snaky) provided the underlying strategy work and the geometry used for rotations and reflections.
- [Trevor Morris's card generator](https://github.com/gotrevor/snaky-15x15/blob/dd44b5443b94d0798b24b3cfa8e1c45e39161b53/tools/cards2lean.py) provided the basis for generating the Lean card data. The historical table is included for regression testing.
- The [accepted 18-move package](https://github.com/mvp593/math/tree/46856f1e37426281a9fd5d16842522111b473df1) and [verification issue #240](https://github.com/bigospeedrun/verifier/issues/240) document the earlier bound. This project reuses the game model, the shared card soundness proofs, and the argument extending a finite card strategy to the infinite grid. The 17-move version updates the horizon, root index, and table reference in `PlanePolicy.lean` and `PlaneBound.lean`. The upstream sources and their notices are preserved under [upstream/](upstream/).
- [Big O Speedrun](https://bigospeedrun.com/other/snaky) maintains the challenge and leaderboard. The [pinned verifier statement](https://github.com/bigospeedrun/verifier/blob/f8820f1322887e7369d7097e68af73be25d2a811/challenges/other-snaky/VerifierStatement.lean) has SHA-256 `49e630b3bab9a3d1006b373edd85cf196eba0f45bdb878e0126db16776ed780b`.
