import Submission.Gen17s18.All

namespace Snaky.Gen17s18

/-- Root height bound from the finite certificate's `Result17s18.lean`. -/
theorem root_height : (getK 1972).all (fun c => decide (c.h ≤ 18)) = true := by
  decide +kernel

end Snaky.Gen17s18
