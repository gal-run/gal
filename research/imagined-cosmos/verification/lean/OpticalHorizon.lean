import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic

/-! Conditional identities for a flat, homogeneous negative-external-vacuum horizon action.
    Dimensional rates and entropy/quantum claims are outside these results. -/
noncomputable section
open Polynomial MeasureTheory Set Filter
open scoped Topology
namespace OpticalHorizon

theorem radial_to_optical (y a ay ayy A U d : ℝ) (hy : 0 < y)
    (h : y^2*(2*ay+y*ayy)-2*y*(a+y*ay)+U*(a*y)^3-A*(a*y)=d*y^3/2) :
    ayy=d/2-U*a^3+(A+2)*a/y^2 := by
  have he : y^2*(ayy-d/2+U*a^3)=(A+2)*a := by
    apply mul_left_cancel₀ (ne_of_gt hy)
    linear_combination h
  rw [← he]
  field_simp [ne_of_gt hy]; ring

theorem weak_flux_derivative (k v k₁ v₁ : ℝ → ℝ) (k₂ v₂ t : ℝ)
    (hk : HasDerivAt k (k₁ t) t) (hv : HasDerivAt v (v₁ t) t)
    (hk₁ : HasDerivAt k₁ k₂ t) (hv₁ : HasDerivAt v₁ v₂ t) :
    HasDerivAt (fun x => k x*v₁ x-k₁ x*v x+3*(k x*v x))
      (k t*(v₂+3*v₁ t)-(k₂-3*k₁ t)*v t) t := by
  convert ((hk.mul hv₁).sub (hk₁.mul hv)).add ((hk.mul hv).const_mul 3) using 1; ring

theorem clamped_weak_integral (k v k₁ v₁ k₂ v₂ force : ℝ → ℝ) (l r A U : ℝ)
    (hk : ∀ t, HasDerivAt k (k₁ t) t) (hv : ∀ t, HasDerivAt v (v₁ t) t)
    (hk₁ : ∀ t, HasDerivAt k₁ (k₂ t) t) (hv₁ : ∀ t, HasDerivAt v₁ (v₂ t) t)
    (eqn : ∀ t, v₂ t+3*v₁ t+U*(v t)^3-A*v t=force t)
    (kc : k l=0 ∧ k r=0 ∧ k₁ l=0 ∧ k₁ r=0)
    (hi : IntervalIntegrable (fun t => k t*force t-
      ((k₂ t-3*k₁ t-A*k t)*v t+U*k t*(v t)^3)) volume l r) :
    (∫ t in l..r, k t*force t-((k₂ t-3*k₁ t-A*k t)*v t+U*k t*(v t)^3))=0 := by
  have hd (t : ℝ) : HasDerivAt (fun x => k x*v₁ x-k₁ x*v x+3*(k x*v x))
      (k t*force t-((k₂ t-3*k₁ t-A*k t)*v t+U*k t*(v t)^3)) t := by
    rw [← eqn t]
    convert weak_flux_derivative k v k₁ v₁ (k₂ t) (v₂ t) t (hk t) (hv t) (hk₁ t) (hv₁ t) using 1; ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hd t) hi]
  simp [kc.1,kc.2.1,kc.2.2.1,kc.2.2.2]

/-- Eliminate the observer distance and the signed first derivative of the scale factor. -/
theorem eliminate_radius (a ap l p q E : ℝ)
    (curve : l^2*(p+q*a^3)=a)
    (slope : 2*l*(p+q*a^3)+l^2*(3*q*a^2*ap)=ap)
    (speed : ap^2=E) :
    E*(-p+2*q*a^3)^2=4*a*(p+q*a^3)^3 := by
  have he : ap*(-p+2*q*a^3) = -2*l*(p+q*a^3)^2 := by
    linear_combination (p+q*a^3)*slope-3*q*a^2*ap*curve
  rw [← speed, ← mul_pow, he]
  linear_combination 4*(p+q*a^3)^3*curve

private def residual (B M L p q : ℝ) : ℝ[X] :=
  C (B*p^2)+C (M*p^2-4*p^3)*X^1+C (-4*B*p*q)*X^3+
  C (L*p^2-4*M*p*q-12*p^2*q)*X^4+C (4*B*q^2)*X^6+
  C (4*M*q^2-4*L*p*q-12*p*q^2)*X^7+C (4*L*q^2-4*q^3)*X^10

private theorem eval_residual (B M L p q x : ℝ) :
    (residual B M L p q).eval x =
    (B+M*x+L*x^4)*(-p+2*q*x^3)^2-4*x*(p+q*x^3)^3 := by
  simp [residual]
  ring

/-- Agreement throughout an open interval of scale factors forces the target radiation
    and dust to vanish and fixes its effective vacuum coefficient. -/
theorem exact_agreement_requires_empty_matter (B M L p q u v : ℝ)
    (huv : u<v) (hq : 0<q)
    (agreement : ∀ a ∈ Set.Ioo u v,
      (B+M*a+L*a^4)*(-p+2*q*a^3)^2=4*a*(p+q*a^3)^3) :
    B=0 ∧ M=0 ∧ p=0 ∧ L=q := by
  have z : residual B M L p q=0 := (residual B M L p q).eq_zero_of_infinite_isRoot
    ((Set.Ioo_infinite huv).mono (by
      intro a ha
      change (residual B M L p q).eval a=0
      rw [eval_residual,agreement a ha,sub_self]))
  have coeff (n : ℕ) := congrArg (fun f : ℝ[X] => f.coeff n) z
  have h6 : 4*B*q^2=0 := by
    have h := coeff 6
    simp only [residual, coeff_add, coeff_C_mul_X_pow, coeff_C, coeff_zero] at h
    norm_num at h
    simpa using h
  have h10 : 4*L*q^2-4*q^3=0 := by
    have h := coeff 10
    simp only [residual, coeff_add, coeff_C_mul_X_pow, coeff_C, coeff_zero] at h
    norm_num at h
    simpa using h
  have h7 : 4*M*q^2-4*L*p*q-12*p*q^2=0 := by
    have h := coeff 7
    simp only [residual, coeff_add, coeff_C_mul_X_pow, coeff_C, coeff_zero] at h
    norm_num at h
    simpa using h
  have h4 : L*p^2-4*M*p*q-12*p^2*q=0 := by
    have h := coeff 4
    simp only [residual, coeff_add, coeff_C_mul_X_pow, coeff_C, coeff_zero] at h
    norm_num at h
    simpa using h
  have nz : q≠0 := ne_of_gt hq
  have zB : B=0 := by
    rcases mul_eq_zero.mp h6 with hb|h
    · rcases mul_eq_zero.mp hb with hf|hb
      · norm_num at hf
      · exact hb
    · exact (pow_ne_zero 2 nz h).elim
  have eqL : L=q := by
    apply sub_eq_zero.mp
    apply (mul_left_cancel₀ (show 4*q^2≠0 by positivity) : ∀ {b c : ℝ}, (4*q^2)*b=(4*q^2)*c → b=c)
    linear_combination h10
  subst L
  have eqM : M=4*p := by
    apply sub_eq_zero.mp
    apply (mul_left_cancel₀ (show 4*q^2≠0 by positivity) : ∀ {b c : ℝ}, (4*q^2)*b=(4*q^2)*c → b=c)
    linear_combination h7
  rw [eqM] at h4
  have pe : p^2=0 := by
    apply (mul_left_cancel₀ (show 27*q≠0 by positivity) : ∀ {b c : ℝ}, (27*q)*b=(27*q)*c → b=c)
    linear_combination -h4
  have zp : p=0 := by nlinarith [sq_nonneg p]
  exact ⟨zB,by rw [eqM,zp];ring,zp,rfl⟩

theorem pure_de_sitter_control (H b γ : ℝ) (x : ℝ) (hH : 0<H)
    (hx : 0<1+H*x) (screen : γ*H^2=2*b+2*H^2) :
    2*H^2/(1+H*x)^3 =
      -2*b*(1/(1+H*x))^3+γ*(1/(1+H*x))/(x+1/H)^2 := by
  have ht : x+1/H=(1+H*x)/H := by field_simp [ne_of_gt hH]; ring
  calc
    2*H^2/(1+H*x)^3=(-2*b+γ*H^2)/(1+H*x)^3 := by rw [screen];ring
    _ = _ := by rw [ht];field_simp [ne_of_gt hH,ne_of_gt hx]

/-- The elimination hypothesis follows from a smooth exact shared optical curve. -/
theorem shared_profile_implies_empty_target (B M L p q u v : ℝ) (huv : u<v) (hq : 0<q)
    (witness : ∀ a ∈ Set.Ioo u v, ∃ ap l : ℝ,
      l^2*(p+q*a^3)=a ∧
      2*l*(p+q*a^3)+l^2*(3*q*a^2*ap)=ap ∧ ap^2=B+M*a+L*a^4) :
    B=0 ∧ M=0 ∧ p=0 ∧ L=q := by
  apply exact_agreement_requires_empty_matter B M L p q u v huv hq
  intro a ha
  obtain ⟨ap,l,h0,h1,h2⟩ := witness a ha
  exact eliminate_radius a ap l p q _ h0 h1 h2

/-- For scale factor a(chi), differentiate the inverse-square radius constraint before
    substituting a Friedmann speed. This also holds at a turning point. -/
theorem differentiated_radius (f : ℝ → ℝ) (x R p q v : ℝ) (hd : HasDerivAt f v x)
    (same : (fun t : ℝ => (t+R)^2*(p+q*(f t)^3)) =ᶠ[nhds x] f) :
    2*(x+R)*(p+q*(f x)^3)+(x+R)^2*(3*q*(f x)^2*v)=v := by
  have hh := (((hasDerivAt_id x).add_const R).pow 2).mul
    (((hd.pow 3).const_mul q).const_add p)
  have h := (hh.congr_of_eventuallyEq same.symm).unique hd
  change (2:ℝ)*(x+R)^1*1*(p+q*(f x)^3)+(x+R)^2*(q*(3*(f x)^2*v))=v at h
  linear_combination h

/-- The observer boundary and two window enclosures bound a finite secant difference. -/
theorem secant_defect (l h fl fh f0 R W G xl xh : ℝ) (hl : 0≤l) (lh : l≤h)
    (chord : h*(fl-f0)≤l*(fh-f0)) (obs : f0-W≤R)
    (low : xl+R≤fl+W+G) (high : fh-W≤xh+R) :
    h*xl-l*xh≤h*(2*W+G) := by
  have h1 := mul_le_mul_of_nonneg_left low (le_trans hl lh)
  have h2 := mul_le_mul_of_nonneg_left high hl
  have h3 := mul_le_mul_of_nonneg_left obs (sub_nonneg.mpr lh)
  linarith only [h1,h2,h3,chord]

theorem joint_endpoint_separation (T G u v k : ℝ) (hk : 0≤k)
    (cert : 0<T-u+k*(G-v)) (endpoint : G≤v) : u<T := by
  nlinarith only [cert,mul_nonpos_of_nonneg_of_nonpos hk (sub_nonpos.mpr endpoint)]

end OpticalHorizon
#print axioms OpticalHorizon.radial_to_optical
#print axioms OpticalHorizon.weak_flux_derivative
#print axioms OpticalHorizon.clamped_weak_integral
#print axioms OpticalHorizon.eliminate_radius
#print axioms OpticalHorizon.exact_agreement_requires_empty_matter
#print axioms OpticalHorizon.pure_de_sitter_control
#print axioms OpticalHorizon.differentiated_radius
#print axioms OpticalHorizon.shared_profile_implies_empty_target

#print axioms OpticalHorizon.secant_defect
#print axioms OpticalHorizon.joint_endpoint_separation
