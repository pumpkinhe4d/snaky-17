#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ -n "${MATH_LEAN_BIN:-}" ]]; then export PATH="$MATH_LEAN_BIN:$PATH"; fi
# Digests of the verifier's pinned Snaky statement and dependency manifest.
sha256sum --check <<'HASHES'
49e630b3bab9a3d1006b373edd85cf196eba0f45bdb878e0126db16776ed780b  Submission/SnakyStatement.lean
7861ef883162a7931bbe75525a823607d90d7810b1d2e39530ec61c56f7a0ca9  lake-manifest.json
HASHES
version=$(lean --version)
printf '%s\n' "$version"
[[ "$version" == 'Lean (version 4.34.1,'* ]]
export LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4}
lake --no-cache build +Submission:olean
lake env lean -DautoImplicit=false Audit.lean
printf '%s\n' 'Snaky Bound 18: frozen statement, exact theorem type and permitted axiom closure passed.'
