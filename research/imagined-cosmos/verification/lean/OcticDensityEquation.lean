import Mathlib

/-!
The inverse equation for the late-time Octic dark-density shape on a > 0.
The model branch uses C > D > 0 and normalizes a = 1 today.
The differential equation itself imposes neither the branch nor a density scale.
-/

noncomputable section

open Set Filter
open scoped Topology

namespace OcticDensityEquation

def density (C D a : ℝ) : ℝ := C - D * a ^ 3

def scaledSlope (ρ : ℝ → ℝ) (a : ℝ) : ℝ := deriv ρ a / a ^ 2

/-- Explicit differentiability prevents the totalized derivative from accepting irregular functions. -/
def Solves (ρ : ℝ → ℝ) : Prop :=
  (∀ a ∈ Ioi (0 : ℝ), DifferentiableAt ℝ ρ a) ∧
  (∀ a ∈ Ioi (0 : ℝ), HasDerivAt (scaledSlope ρ) 0 a)

theorem density_derivative (C D a : ℝ) :
    HasDerivAt (density C D) (-3 * D * a ^ 2) a := by
  rw [show -3 * D * a ^ 2 = 0 - (0 * a ^ 3 + D * (3 * a ^ 2 * 1)) by ring]
  exact (hasDerivAt_const a C).sub ((hasDerivAt_const a D).mul ((hasDerivAt_id a).pow 3))

theorem model_solves (C D : ℝ) : Solves (density C D) := by
  refine ⟨fun a _ => (density_derivative C D a).differentiableAt, ?_⟩
  intro a ha
  have he : scaledSlope (density C D) =ᶠ[𝓝 a] (fun _ => -3 * D) := by
    filter_upwards [isOpen_Ioi.mem_nhds ha] with x hx
    unfold scaledSlope
    rw [(density_derivative C D x).deriv]
    exact (div_eq_iff (pow_ne_zero 2 (ne_of_gt hx))).2 (by ring)
  exact (hasDerivAt_const a (-3 * D)).congr_of_eventuallyEq he

/-- Every regular solution on the connected positive axis is fixed by two initial data. -/
theorem classified {ρ : ℝ → ℝ} (h : Solves ρ) :
    (Ioi (0 : ℝ)).EqOn ρ (density (ρ 1 - deriv ρ 1 / 3) (-deriv ρ 1 / 3)) := by
  have one : (1 : ℝ) ∈ Ioi (0 : ℝ) := by norm_num
  have hs : DifferentiableOn ℝ (scaledSlope ρ) (Ioi 0) :=
    fun x hx => (h.2 x hx).differentiableAt.differentiableWithinAt
  have hz : (Ioi (0 : ℝ)).EqOn (deriv (scaledSlope ρ)) 0 :=
    fun x hx => (h.2 x hx).deriv
  apply isOpen_Ioi.eqOn_of_deriv_eq (convex_Ioi (0 : ℝ)).isPreconnected
    (fun x hx => (h.1 x hx).differentiableWithinAt)
    (fun x _ => (density_derivative _ _ x).differentiableAt.differentiableWithinAt) _ one
  · simp only [density, one_pow, mul_one]
    ring
  · intro x hx
    have hsame := isOpen_Ioi.is_const_of_deriv_eq_zero (convex_Ioi (0 : ℝ)).isPreconnected hs hz hx one
    have hr : deriv ρ x / x ^ 2 = deriv ρ 1 := by simpa [scaledSlope] using hsame
    have hprod := (div_eq_iff (pow_ne_zero 2 (ne_of_gt hx))).1 hr
    rw [(density_derivative _ _ x).deriv]
    calc
      deriv ρ x = deriv ρ 1 * x ^ 2 := hprod
      _ = -3 * (-deriv ρ 1 / 3) * x ^ 2 := by ring

/-- Positive rescaling preserves every ratio to today's density. -/
theorem same_relative_history (C D s a : ℝ) (hs : s ≠ 0) (hCD : D < C) :
    density (s*C) (s*D) a / density (s*C) (s*D) 1 =
      density C D a / density C D 1 := by
  have h0 : C - D ≠ 0 := ne_of_gt (sub_pos.mpr hCD)
  simp only [density, one_pow, mul_one]
  rw [show s*C - s*D = s*(C-D) by ring]
  field_simp [hs, h0]

/-- Even on the positive decreasing branch the equation permits distinct present densities. -/
theorem scale_is_free (C D : ℝ) (hD : 0 < D) (hCD : D < C) :
    Solves (density C D) ∧ Solves (density (2*C) (2*D)) ∧
    0 < 2*D ∧ 2*D < 2*C ∧
    (∀ a : ℝ, density (2*C) (2*D) a = 2 * density C D a) ∧
    density (2*C) (2*D) 1 ≠ density C D 1 := by
  refine ⟨model_solves _ _, model_solves _ _, by linarith, by linarith, ?_, ?_⟩
  · intro a
    unfold density
    ring
  · simp only [density, one_pow, mul_one]
    linarith

/-- On a homogeneous background, separate conservation fixes the pressure for this shape. -/
theorem pressure_of_conservation (C D a p : ℝ)
    (hc : a * deriv (density C D) a + 3 * (density C D a + p) = 0) :
    p = C - 2 * density C D a := by
  rw [(density_derivative C D a).deriv] at hc
  unfold density at *
  linarith only [hc, show a * (-3 * D * a ^ 2) = -3 * (D * a ^ 3) by ring]

/-- A separately conserved component with vacuum pressure has constant density on a > 0. -/
theorem vacuum_is_constant {ρ : ℝ → ℝ}
    (hd : DifferentiableOn ℝ ρ (Ioi 0))
    (hc : ∀ a ∈ Ioi (0 : ℝ), a * deriv ρ a + 3 * (ρ a + (-ρ a)) = 0)
    {x y : ℝ} (hx : x ∈ Ioi (0 : ℝ)) (hy : y ∈ Ioi (0 : ℝ)) : ρ x = ρ y := by
  apply isOpen_Ioi.is_const_of_deriv_eq_zero (convex_Ioi (0 : ℝ)).isPreconnected hd _ hx hy
  intro a ha
  have eq : a * deriv ρ a = 0 := by simpa using hc a ha
  exact (mul_eq_zero.mp eq).resolve_left (ne_of_gt ha)

end OcticDensityEquation

#print axioms OcticDensityEquation.density_derivative
#print axioms OcticDensityEquation.model_solves
#print axioms OcticDensityEquation.classified
#print axioms OcticDensityEquation.same_relative_history
#print axioms OcticDensityEquation.scale_is_free

#print axioms OcticDensityEquation.pressure_of_conservation
#print axioms OcticDensityEquation.vacuum_is_constant
