import Sharpness

/-! Reject changes that introduce unfinished proofs or new axioms in either
    bound or in the history-based deterministic selector. -/

/-- info: 'Prism.theorem10c_upper' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Prism.theorem10c_upper

/-- info: 'Prism.theorem9_lower' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Prism.theorem9_lower

/-- info: 'Prism.nextBatch_uses_only_history' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Prism.nextBatch_uses_only_history

/-- info: 'Prism.nextBatch_legal' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Prism.nextBatch_legal
