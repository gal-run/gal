import Mathlib

/-! Sign and normalization tests for the published leading-order vacuum energies,
and the independent local data needed to determine both condensate coefficients. -/
noncomputable section
open Set

namespace StringVacuumScale

def track (x : ℝ) := -2*x^28+252*x^29

theorem track_derivative (x : ℝ) :
    HasDerivAt track (x^27*(7308*x-56)) x := by
  have hid : HasDerivAt (fun y : ℝ => y) 1 x := hasDerivAt_id x
  have h := ((hid.pow 28).const_mul (-2 : ℝ)).add ((hid.pow 29).const_mul (252 : ℝ))
  rw [show x^27*(7308*x-56) = -2*((28:ℝ)*x^27*1)+252*((29:ℝ)*x^28*1) by ring]
  exact h

/-- x encodes the positive exponential. The root at zero is outside the physical domain. -/
theorem track_unique {x : ℝ} (hx : 0 < x) :
    deriv track x = 0 ↔ x = 56/7308 := by
  rw [(track_derivative x).deriv, mul_eq_zero]
  constructor
  · rintro (hz | hz)
    · exact (pow_ne_zero 27 hx.ne' hz).elim
    · linarith
  · intro h
    right
    rw [h]
    norm_num

theorem track_value {x : ℝ} (h : 7308*x = 56) :
    track x = -(2/29)*x^28 := by
  unfold track
  linear_combination (x^28 / 29)*h

theorem supersymmetric_sign {eK normW M2 : ℝ} (he : 0 < eK) (hW : 0 < normW)
    (hM : 0 < M2) : -3*eK*normW^2/M2 < 0 := by
  have hn : (0:ℝ) < 3*eK*normW^2 := by positivity
  apply div_neg_of_neg_of_pos _ hM
  linarith

/-- F has already been normalized; U is the sum of physical uplift terms. -/
theorem entry_difference (F U factor : ℝ) :
    (F+U)-(F+factor*U) = (1-factor)*U := by ring

theorem cut_for_zero {F U cut : ℝ} (hU : 0 < U) :
    F+(1-cut)*U ≤ 0 ↔ (F+U)/U ≤ cut := by
  rw [div_le_iff₀ hU]
  constructor <;> intro h <;> linarith

/-- A uniform error bound over the basin controls the re-minimized energy, even if
the minimizing point changes. Existence and basin membership of both minimizers are explicit. -/
theorem minimum_error {X : Type*} (basin : Set X) (V W : X → ℝ) (x y : X) (eps : ℝ)
    (hx : x ∈ basin) (hy : y ∈ basin) (hmin : ∀ z ∈ basin, V x ≤ V z)
    (hminW : ∀ z ∈ basin, W y ≤ W z)
    (herr : ∀ z ∈ basin, |W z-V z| ≤ eps) : |W y-V x| ≤ eps := by
  apply abs_le.mpr
  have h1 := (abs_le.mp (herr y hy)).1
  have h2 := (abs_le.mp (herr x hx)).2
  constructor <;> linarith [hmin y hy, hminW x hx]

/-- A positive boundary energy gap larger than twice the uniform error prevents a
perturbed minimizer from landing on that boundary. -/
theorem boundary_gap {base boundary pertBase pertBoundary eps : ℝ}
    (hg : 2*eps < boundary-base) (h1 : |pertBase-base| ≤ eps)
    (h2 : |pertBoundary-boundary| ≤ eps) : pertBase < pertBoundary := by
  linarith [(abs_le.mp h1).2,(abs_le.mp h2).1]

/-- A quadratic-form lower bound survives a smaller, uniformly bounded Hessian error. -/
theorem positive_second_variation {q error bound gap v2 : ℝ}
    (hv : 0 < v2) (hg : bound < gap) (hq : gap*v2 ≤ q)
    (he : |error| ≤ bound*v2) : 0 < q+error := by
  have h := mul_lt_mul_of_pos_right hg hv
  linarith [(abs_le.mp he).1]

/-- Numerator is x⁴ H²; x=V_cell/V_b. The coefficients give the first two regular
Taylor jets without dividing by the vanishing Hubble parameter at the bounce. -/
def profileNumerator (A B C D x : ℝ) :=
  A*(x^2-x)+B*(x-1)+C*(x^4-x)-D*(x^5-x)

theorem bounce_expansion (A B C D h : ℝ) :
    profileNumerator A B C D (1+h) =
      (A+B+3*C-4*D)*h+(A+6*C-10*D)*h^2+
      (4*C-10*D)*h^3+(C-5*D)*h^4-D*h^5 := by
  unfold profileNumerator
  ring

/-- For F=H², the coefficient of h² in (1+h)⁴ F(1+h) is F''(1)/2 + 4 F'(1). -/
theorem bounce_second_jet {A B C D first second : ℝ}
    (h1 : first = A+B+3*C-4*D) (h2 : second/2+4*first = A+6*C-10*D) :
    second = -6*A-8*B-12*C+12*D := by linarith

theorem two_bounce_inputs {C D L J : ℝ} (hl : L=3*C-4*D) (hj : J= -12*C+12*D) :
    C= -L-J/3 ∧ D= -L-J/4 := by constructor <;> linarith

theorem one_bounce_input_still_free (C D shift : ℝ) :
    3*(C+4*shift)-4*(D+3*shift) = 3*C-4*D := by ring

/-- In flat proper-time FLRW the curvature second derivative supplies the other jet. -/
theorem proper_bounce_inversion {s t rtt : ℝ} (hs : s ≠ 0)
    (hr : rtt = 9/2*s*(21*s+9*t)) : t=(2*rtt/(9*s)-21*s)/9 := by
  field_simp [hs]
  linear_combination -2*hr

theorem radiation_active_density {rho p : ℝ} (h : 0 < rho) (hp : p=rho/3) :
    0 < rho+3*p := by linarith

end StringVacuumScale

#print axioms StringVacuumScale.track_derivative
#print axioms StringVacuumScale.track_unique
#print axioms StringVacuumScale.track_value
#print axioms StringVacuumScale.supersymmetric_sign
#print axioms StringVacuumScale.entry_difference
#print axioms StringVacuumScale.cut_for_zero
#print axioms StringVacuumScale.minimum_error
#print axioms StringVacuumScale.boundary_gap
#print axioms StringVacuumScale.positive_second_variation
#print axioms StringVacuumScale.bounce_expansion
#print axioms StringVacuumScale.bounce_second_jet
#print axioms StringVacuumScale.two_bounce_inputs
#print axioms StringVacuumScale.one_bounce_input_still_free
#print axioms StringVacuumScale.proper_bounce_inversion
#print axioms StringVacuumScale.radiation_active_density
