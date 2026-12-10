import Submission.Gen21s17.All

namespace Snaky.Gen21s17

/-- Root height bound for the generated 21 × 21 table. -/
theorem root_height : (getK 10801).all (fun c => decide (c.h ≤ 17)) = true := by
  decide +kernel

end Snaky.Gen21s17
