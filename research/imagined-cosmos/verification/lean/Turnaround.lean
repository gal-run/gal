import Mathlib
/-! Weak-field interpretation of the measured material turnaround requires a scalar/matter velocity comparison.
All inequalities here are in dimensionless areal-radius and proper-velocity units. -/
namespace Turnaround
noncomputable section

theorem wronskian_source (b q mu : ℝ) (hb : 0 < b) :
    b*((1+mu/b^3)*q)-(b-mu/(2*b^2))*q=3*mu*q/(2*b^2) := by
  field_simp
  ring

theorem radial_ordering (Ht b r Rprime dHdK Kprime : ℝ)
    (hb : 0 ≤ b) (hr : 0 ≤ r) (hR : 0 < Rprime) (h1 : dHdK ≤ 0) (h2 : Kprime ≤ 0) :
    Ht ≤ Ht+r*b*dHdK*Kprime/(3*Rprime) := by
  have h := mul_nonneg_of_nonpos_of_nonpos h1 h2
  have hh : 0 ≤ r*b*(dHdK*Kprime)/(3*Rprime) := by positivity
  exact le_add_of_nonneg_right (by simpa only [mul_assoc] using hh)

theorem clock_precedes_turnaround (p t : ℝ) (hp : 0 < p) (ht : 0 < t) : 1 < 1+2*p*t := by
  have h : 0 < 2*p*t := by positivity
  linarith

theorem integrated_momentum_floor (B avg boundary matter M U : ℝ)
    (ha : 0 ≤ avg) (hB : B=1+avg-boundary+matter) (hm : -M*U ≤ matter) :
    1-boundary-M*U ≤ B := by linarith

theorem clock_boundary_term (s e t : ℝ) (hs : 0 ≤ s) (he : 0 < e) (ht : 0 < t)
    (hv : 0 < 2*s-4*e*t^2) : 2*e*t < Real.sqrt (2*s*e) := by
  have h0 : 0 ≤ 2*s*e := by positivity
  have hq := Real.sq_sqrt h0
  have hn := Real.sqrt_nonneg (2*s*e)
  have hE := mul_pos he hv
  by_contra! hh
  have hP := mul_nonneg (sub_nonneg.mpr hh) (show 0 ≤ 2*e*t+Real.sqrt (2*s*e) by positivity)
  nlinarith

theorem kinematic_tilt_necessity (y v B rel gamma cap U margin : ℝ)
    (hy : 0 < y) (hg : 0 ≤ gamma) (hc : 0 < gamma+y*cap)
    (hU : -U ≤ rel) (hB : margin-cap*U ≤ B) (hv : v=y*B+gamma*rel) :
    (y*margin-v)/(gamma+y*cap) ≤ U := by
  apply (div_le_iff₀ hc).2
  have h1 := mul_le_mul_of_nonneg_left hB hy.le
  have h2 := mul_le_mul_of_nonneg_left hU hg
  nlinarith

theorem mass_moment_envelope (moment mass R : ℝ) (hR : 0 < R) (hm : moment ≤ R*mass) :
    moment/R^2 ≤ mass/R := by
  field_simp
  nlinarith

theorem zero_velocity_rms_budget (U needed residual : ℝ)
    (h : needed ≤ U+residual) (hR : residual ≤ needed/3) : 2*needed/3 ≤ U := by linarith
end
end Turnaround
#print axioms Turnaround.wronskian_source
#print axioms Turnaround.radial_ordering
#print axioms Turnaround.clock_precedes_turnaround
#print axioms Turnaround.integrated_momentum_floor
#print axioms Turnaround.clock_boundary_term
#print axioms Turnaround.kinematic_tilt_necessity
#print axioms Turnaround.mass_moment_envelope
#print axioms Turnaround.zero_velocity_rms_budget
