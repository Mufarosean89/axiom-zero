import Mathlib.Tactic

def safe_divide (x y : ℤ) : Option ℤ :=
  if y = 0 then none else some (x / y)

theorem safe_divide_correct (x y : ℤ) :
  (y ≠ 0 → safe_divide x y = some (x / y)) ∧
  (y = 0 → safe_divide x y = none) := by
  constructor
  · intro h_nonzero
    simp [safe_divide]
    rw [if_neg h_nonzero]
  · intro h_zero
    simp [safe_divide]
    rw [if_pos h_zero]
