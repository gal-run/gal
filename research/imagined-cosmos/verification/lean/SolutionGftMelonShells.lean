import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftMelonShells

noncomputable def fixedFaceMajorant (a c k : ℝ) : ℝ :=
  min a c * min a k * min c k / (a^2 * c^2)

def edgeEnds (e : Fin 6) : Fin 4 × Fin 4 :=
  match e.val with
  | 0 => (0,1)
  | 1 => (0,2)
  | 2 => (0,3)
  | 3 => (1,2)
  | 4 => (1,3)
  | _ => (2,3)

def present (m : Fin 64) (e : Fin 6) : ℕ := (m.val / 2^e.val) % 2

def degree (m : Fin 64) (v : Fin 4) : ℕ :=
  ∑ e : Fin 6, if (edgeEnds e).1 = v ∨ (edgeEnds e).2 = v then present m e else 0

def zeroCount (m : Fin 64) : ℕ := 6 - ∑ e : Fin 6, present m e

def validZeroPatterns (n : ℕ) : ℕ :=
  ((Finset.univ : Finset (Fin 64)).filter fun m =>
    (∀ v : Fin 4, degree m v ≠ 1) ∧ zeroCount m = n).card

theorem sorted_fixed_face_majorant (a c k : ℝ) (ha : 0 < a) (hc : 0 < c) (h : a ≤ c) :
    fixedFaceMajorant a c k = (min a k/a) * (min c k/c^2) := by
  unfold fixedFaceMajorant
  rw [min_eq_left h]
  field_simp

theorem fixed_face_majorant_cases (a c k : ℝ) (ha : 0 < a) (hc : 0 < c) (h : a ≤ c) :
    (c ≤ k → fixedFaceMajorant a c k = 1/c) ∧
    (a ≤ k → k ≤ c → fixedFaceMajorant a c k = k/c^2) ∧
    (k ≤ a → fixedFaceMajorant a c k = k^2/(a*c^2)) := by
  rw [sorted_fixed_face_majorant a c k ha hc h]
  refine ⟨?_, ?_, ?_⟩
  · intro hck
    rw [min_eq_left (le_trans h hck), min_eq_left hck, div_self (ne_of_gt ha), one_mul]
    field_simp
  · intro hak hkc
    rw [min_eq_left hak, min_eq_right hkc, div_self (ne_of_gt ha), one_mul]
  · intro hka
    rw [min_eq_right hka, min_eq_right (le_trans hka h)]
    field_simp

set_option maxHeartbeats 2000000 in
theorem tetrahedral_zero_patterns :
    [validZeroPatterns 0,validZeroPatterns 1,validZeroPatterns 2,validZeroPatterns 3,
      validZeroPatterns 4,validZeroPatterns 5,validZeroPatterns 6] = [1,6,3,4,0,0,1] := by
  decide

theorem zero_face_zeta_weight (z2 z3 z4 : ℝ) :
    1 + 6*(3*z3 - 2*z2 + 2 - z4) + 3*(z4-1) + 4*(z2-1) =
      18*z3 - 8*z2 - 3*z4 + 6 := by ring

theorem euler_harmonic_pair_telescope (a b : ℝ) (ha : 0 < a) (hb : 0 < b) :
    1/(a*b*(a+b)) = (1/b-1/(a+b))/a^2 := by
  have h : a+b ≠ 0 := ne_of_gt (add_pos ha hb)
  field_simp
  ring

theorem unequal_trivalent_closure_square (C Q : ℝ) :
    (-C/2)^2/3 - (Q-C^2/4)/2 + ((C^2-Q)/2)/6
      - (Q-C^2/2)/6 - (-C/2)/9 + C/24 + 1/72 =
    3*(C^2-2*Q)/8 + 7*C/72 + 1/72 := by ring

theorem two_equal_spin_soft_square (a b : ℝ) :
    (3/8 : ℝ)*((2*a+b)^2-2*(2*a^2+b^2)) + 7*(2*a+b)/72 + 1/72 =
     (3*b/2+7/36)*a - 3*b^2/8 + 7*b/72 + 1/72 := by ring

theorem small_minimum_face_dyadic_exponent (theta : ℝ) (h : theta < 1/3) :
    3*theta-1 < 0 := by linarith

end ImaginedCosmos.Census.GftMelonShells
