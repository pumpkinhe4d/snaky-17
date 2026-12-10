import Submission
import Lean.Util.CollectAxioms

-- SnakyStatement.lean is compared byte-for-byte to the trusted source by verify.sh.
example : BigOSpeedrun.Snaky.Bound 18 := Race.bound

#check Race.bound
#print axioms Race.bound

open Lean in
run_cmd do
  let env ← getEnv
  let some (.thmInfo info) := env.find? `Race.bound
    | throwError "Race.bound is not a theorem"
  let expected := mkApp (.const `BigOSpeedrun.Snaky.Bound []) (mkNatLit 18)
  unless info.levelParams.isEmpty && info.type == expected do
    throwError "Race.bound does not have the exact closed type BigOSpeedrun.Snaky.Bound 18"
  let allowed : List Name := [`propext, `Quot.sound, `Classical.choice]
  for name in ← collectAxioms `Race.bound do
    unless allowed.contains name do
      throwError "Forbidden axiom: {name}"
