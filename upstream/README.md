# Snaky in 18 Maker moves on the infinite board

The local target is `Race.bound : BigOSpeedrun.Snaky.Bound 18` in `Submission.lean`. It uses the official Snaky model; the board is `ℤ × ℤ`, not a finite subboard and not a quotient.

## Proof

The `Gen17s18` certificate supplies 1,973 cards and root 1972 at the identity placement. `Root18.lean` checks the height bound. `planeRootOK_of_rootOK` uses the finite root check to get the empty Maker prerequisite and a valid orientation; it drops the board-fit condition. The card computations are kernel-checked (`decide +kernel`), including the root checks. A separate full `leanchecker` replay was attempted as an additional audit but exceeded the local command window; that optional replay is not claimed as passing.

`PlanePolicy.lean` uses the accepted 19-move policy and its plane soundness argument at horizon 18. The pass hint handles any Breaker reply outside the placed card's territory, including replies beyond the finite board used to generate the cards. Affine composition and the six-cell shape lemma connect card wins to the frozen `HasSnaky`. The policy chooses a fresh cell even outside the invariant; a Snaky made early persists in all later Maker sets. `PlaneBound.lean` proves the exact card counts and disjointness in the frozen play model, including disjointness from Breaker's pile **before** the last Maker claim.

## Reproduce locally

Use Lean `leanprover/lean4:v4.34.1` and the checked-in verifier manifest (Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`). In the math VM, from this directory, the offline setup is:

```sh
export PATH=/work/.math-state/lean-cache/elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
mkdir -p .lake
# Run the next line only if .lake/packages does not already exist.
ln -s /work/problems/catalan/candidate-269.78163755-434/.lake/packages .lake/packages
./verify.sh
```

To reproduce outside the VM, use the pinned compiler, run `lake exe cache get` for the pinned Mathlib dependencies, and run `./verify.sh`. The script checks the byte-identical frozen definitions and manifest, builds with `autoImplicit = false` using Lean's kernel, and separately checks the exact theorem type and transitive axiom set. `Audit.lean` is a local check, not part of the `Submission` source root. Only `Submission.lean` and `Submission/**/*.lean` are proof inputs for the issue profile.

## Provenance

* Strategy: Nándor Sieben's `proof-sequence-18.html.gz`, [upstream strategy](https://github.com/nandorsieben/Snaky/blob/da8236fac73a66ac0054aab4456e6f56da69916c/proof-sequence-18.html.gz), building on OpenAI's 21-move construction.
* Finite card certificate: gotrevor's `snaky-15x15` at `dd44b5443b94d0798b24b3cfa8e1c45e39161b53`, [upstream source](https://github.com/gotrevor/snaky-15x15/tree/dd44b5443b94d0798b24b3cfa8e1c45e39161b53). `Gen17s18/` changes only the `Snaky.` import prefix to `Submission.`. The root height lemma is from `Result17s18.lean` in that archive. The shared card-checker files come from the policy snapshot below; the `CardsSound.lean` port drops two unused `simp` arguments.
* Infinite policy, geometry and game bookkeeping: MultiAgency's accepted 19-move development (verifier issue 137; `darkhipo/snaky-nineteen` at `880106a09c1554ab6e5b551b9a9403e7c4acf639`, [upstream source](https://github.com/darkhipo/snaky-nineteen/tree/880106a09c1554ab6e5b551b9a9403e7c4acf639)). This package changes the card table, root and move horizon, not the pass rule or default fresh-cell branch.
* Frozen model: [verifier statement](https://github.com/bigospeedrun/verifier/blob/1f893c0a3e4828675be3a8d268df0fddaa0fe9ba/challenges/other-snaky/VerifierStatement.lean), with definitions from OpenAI's `SnakyTwentyOne.lean` at `1581d4cbdd69a0faf34b2089614fe2a814316a6a`. The target parameterization is credited in that file. See `LICENSE` and the inherited [upstream notice](NOTICE.md).
