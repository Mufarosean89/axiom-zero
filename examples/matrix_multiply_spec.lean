import Mathlib.Tactic
import Mathlib.LinearAlgebra.Matrix.Basic

variable {m n p : ℕ}

def matrix_multiply (A : Matrix (Fin m) (Fin n) ℝ) (B : Matrix (Fin n) (Fin p) ℝ) : 
  Matrix (Fin m) (Fin p) ℝ := A * B

theorem matrix_multiply_assoc : 
  ∀ (A : Matrix (Fin m) (Fin n) ℝ) (B : Matrix (Fin n) (Fin p) ℝ) (C : Matrix (Fin p) (Fin 4) ℝ),
  matrix_multiply (matrix_multiply A B) C = matrix_multiply A (matrix_multiply B C) := by
  intro A B C
  simp [matrix_multiply]
  rw [Matrix.mul_assoc]
