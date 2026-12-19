import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Polynomial
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Tactic

/-! Whether the homogeneous Li–Miao horizon model can fix the expansion rate by itself:
its first integral, its scaling symmetry and its exact de Sitter solution. -/
namespace HorizonClosure

noncomputable def second (m k g b a x : ℝ) := m/2+2*b*a^3-k*a+g*a*x^2
/-- The radiation-like constant of the first integral. -/
noncomputable def integral (m k g b a v x : ℝ) := v^2-(m*a+b*a^4-k*a^2+g*a^2*x^2)

/-- The first integral is not conserved: it has its own equation, so the constraint
adds one unknown with one equation. -/
theorem first_integral (m k g b s : ℝ) (a v x : ℝ→ℝ)
    (da : HasDerivAt a (v s) s) (dv : HasDerivAt v (second m k g b (a s) (x s)) s)
    (dx : HasDerivAt x (-(x s)^2) s) :
    HasDerivAt (fun t => integral m k g b (a t) (v t) (x t)) (2*g*(a s)^2*(x s)^3) s := by
  have h1 := dv.pow 2
  have h2 := da.const_mul m
  have h3 := (da.pow 4).const_mul b
  have h4 := (da.pow 2).const_mul k
  have h5 := ((da.pow 2).const_mul g).mul (dx.pow 2)
  have h := HasDerivAt.sub h1 (HasDerivAt.add (HasDerivAt.sub (HasDerivAt.add h2 h3) h4) h5)
  convert h using 1
  · rfl
  · dsimp [second]
    ring

/-- Scaling symmetry: stretching the light-ray coordinate by s maps solutions to solutions
with dust, curvature and vacuum divided by s² and the horizon length multiplied by s. -/
theorem scaled_solution (m k g b R s t : ℝ) (a v : ℝ→ℝ) (hs : s≠0) (hu : t+s*R≠0)
    (da : ∀ y, HasDerivAt a (v y) y)
    (dv : ∀ y, HasDerivAt v (second m k g b (a y) (1/(y+R))) y) :
    HasDerivAt (fun y => a (y/s)) (v (t/s)/s) t ∧
    HasDerivAt (fun y => v (y/s)/s)
      (second (m/s^2) (k/s^2) g (b/s^2) (a (t/s)) (1/(t+s*R))) t := by
  have hd : HasDerivAt (fun y : ℝ => y/s) (1/s) t := by
    simpa using (hasDerivAt_id t).div_const s
  have e : t/s+R = (t+s*R)/s := by field_simp
  constructor
  · exact (HasDerivAt.comp t (da (t/s)) hd).congr_deriv (by ring)
  · have h := (HasDerivAt.comp t (dv (t/s)) hd).div_const s
    refine h.congr_deriv ?_
    unfold second
    rw [e]
    field_simp

/-- Under the scaling the first integral is divided by s². -/
theorem integral_scales (m k g b a v x s : ℝ) (hs : s≠0) :
    integral (m/s^2) (k/s^2) g (b/s^2) a (v/s) (x/s) = integral m k g b a v x/s^2 := by
  unfold integral
  field_simp

/-- The expansion rate is divided by s, and the deceleration is unchanged. -/
theorem clock_scales (a v w s : ℝ) (ha : a≠0) (hv : v≠0) (hs : s≠0) :
    -(v/s)/a^2 = (-v/a^2)/s ∧
    (w/s^2)/(a^3*(-(v/s)/a^2)^2) = w/(a^3*(-v/a^2)^2) := by
  constructor
  · field_simp
  · field_simp

/-- The scale factor 1/(H u) and its first two derivatives along the ray. -/
theorem de_sitter_derivatives (H u : ℝ) (hH : 0<H) (hu : 0<u) :
    HasDerivAt (fun y : ℝ => (H*y)⁻¹) (-(1/(H*u^2))) u ∧
    HasDerivAt (fun y : ℝ => -(1/H)*(y^2)⁻¹) (2/(H*u^3)) u := by
  have hH' := hH.ne'
  have hu' := hu.ne'
  constructor
  · have h := ((hasDerivAt_id u).const_mul H).inv (by simpa using mul_ne_zero hH' hu')
    refine (h.congr_deriv ?_)
    simp only [id]
    field_simp
  · have h := (((hasDerivAt_id u).pow 2).inv (by simpa using pow_ne_zero 2 hu')).const_mul (-(1/H))
    refine (h.congr_deriv ?_)
    simp only [id, Pi.pow_apply]
    field_simp
    rw [show (2:ℕ)-1 = 1 from rfl, pow_one]
    push_cast
    ring

/-- 1/(H u) solves the optical equation without dust and curvature exactly when
(2-γ) H² = 2b: the rate is the external vacuum rescaled. -/
theorem de_sitter_iff (g b H u : ℝ) (hH : 0<H) (hu : 0<u) :
    second 0 0 g b (H*u)⁻¹ (1/u) = 2/(H*u^3) ↔ (2-g)*H^2 = 2*b := by
  have hH' := hH.ne'
  have hu' := hu.ne'
  unfold second
  constructor
  · intro h
    field_simp at h
    linarith
  · intro h
    have hb : b = (2-g)*H^2/2 := by linarith
    rw [hb]
    field_simp
    ring

/-- On that solution the radiation-like constant is negative and not zero. -/
theorem de_sitter_constant (g b H u : ℝ) (hH : 0<H) (hu : 0<u) (h : (2-g)*H^2 = 2*b) :
    integral 0 0 g b (H*u)⁻¹ (-(1/(H*u^2))) (1/u) = -g/(2*H^2*u^4) := by
  have hH' := hH.ne'
  have hu' := hu.ne'
  have hb : b = (2-g)*H^2/2 := by linarith
  unfold integral
  rw [hb]
  field_simp
  ring

end HorizonClosure
#print axioms HorizonClosure.first_integral
#print axioms HorizonClosure.scaled_solution
#print axioms HorizonClosure.integral_scales
#print axioms HorizonClosure.clock_scales
#print axioms HorizonClosure.de_sitter_derivatives
#print axioms HorizonClosure.de_sitter_iff
#print axioms HorizonClosure.de_sitter_constant
