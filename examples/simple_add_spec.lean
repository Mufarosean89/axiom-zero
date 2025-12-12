import Mathlib.Tactic

def add (a b : ℤ) : ℤ := a + b

theorem add_commutative : ∀ (x y : ℤ), add x y = add y x := by
  intro x y
  simp [add]
  ring

theorem add_zero : ∀ (n : ℤ), add n 0 = n := by
  intro n
  simp [add]
