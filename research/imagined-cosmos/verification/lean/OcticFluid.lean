import Mathlib

/-! A conserved one-current, isentropic perfect fluid is a physical hypothesis.
The polynomial is a normalized homogeneous expansion. Identifying it with the
density in Einstein gravity is an additional premise. Units have c=1. -/
noncomputable section
namespace OcticFluid

def residual (C D n : ℝ) : ℝ := C-D/n
def full (A B C D n : ℝ) : ℝ := C-D/n+A*n^2+(-A+B-C+D)*n^3-B*n^4
def slope (A B C D n : ℝ) : ℝ := D/n^2+2*A*n+3*(-A+B-C+D)*n^2-4*B*n^3
def curvature (A B C D n : ℝ) : ℝ := -2*D/n^3+2*A+6*(-A+B-C+D)*n-12*B*n^2

theorem residual_deriv (C D : ℝ) {n : ℝ} (hn : n≠0) :
    HasDerivAt (residual C D) (D/n^2) n := by
  have h := (hasDerivAt_const n C).sub ((hasDerivAt_const n D).div (hasDerivAt_id n) hn)
  apply h.congr_deriv
  simp
  ring

theorem residual_second (D : ℝ) {n : ℝ} (hn : n≠0) :
    HasDerivAt (fun z : ℝ => D/z^2) (-2*D/n^3) n := by
  have h := (hasDerivAt_const n D).div ((hasDerivAt_id n).pow 2) (pow_ne_zero 2 hn)
  apply h.congr_deriv
  simp
  field_simp

theorem isentropic_pressure (C D : ℝ) {n : ℝ} (hn : n≠0) :
    n*(D/n^2)-residual C D n=C-2*residual C D n := by
  unfold residual
  field_simp
  ring

theorem positive_enthalpy {D n : ℝ} (hD : 0<D) (hn : 0<n) (C : ℝ) :
    0<residual C D n+(C-2*residual C D n) := by
  unfold residual
  linarith [div_pos hD hn]

theorem barotropic_speed (D n : ℝ) (hD : D≠0) (hn : n≠0) :
    n*(-2*D/n^3)/(D/n^2) = -2 := by field_simp

theorem full_derivative (A B C D : ℝ) {n : ℝ} (hn : n≠0) :
    HasDerivAt (full A B C D) (slope A B C D n) n := by
  have h := (((residual_deriv C D hn).add (((hasDerivAt_id n).pow 2).const_mul A)).add
    (((hasDerivAt_id n).pow 3).const_mul (-A+B-C+D))).sub (((hasDerivAt_id n).pow 4).const_mul B)
  apply h.congr_deriv
  simp [slope]
  ring

theorem full_second (A B C D : ℝ) {n : ℝ} (hn : n≠0) :
    HasDerivAt (slope A B C D) (curvature A B C D n) n := by
  have h := (((residual_second D hn).add ((hasDerivAt_id n).const_mul (2*A))).add
    (((hasDerivAt_id n).pow 2).const_mul (3*(-A+B-C+D)))).sub
    (((hasDerivAt_id n).pow 3).const_mul (4*B))
  apply h.congr_deriv
  simp [curvature]
  ring

theorem bounce_density (A B C D : ℝ) : full A B C D 1=0 := by unfold full; ring

theorem bounce_enthalpy (A B C D : ℝ) : slope A B C D 1= -(A+B+3*C-4*D) := by
  unfold slope
  ring

theorem nondegenerate_bounce {A B C D : ℝ} (h : 4*D<A+B+3*C) : slope A B C D 1<0 := by
  rw [bounce_enthalpy]; linarith

theorem benchmark_concavity {n : ℝ} (hn : 0<n) : curvature 1 1 1 (1/10) n<0 := by
  have hn3 : 0<n^3 := pow_pos hn 3
  change -(2:ℝ)*(1/10)/n^3+2*1+6*(-1+1-1+1/10)*n-12*1*n^2<0
  by_cases ht : n≤1/3
  · have hb : n^3≤(1/3:ℝ)^3 := by gcongr
    have hq : (27/5:ℝ)≤(1/5)/n^3 := (le_div_iff₀ hn3).2 (by nlinarith)
    rw [show -(2:ℝ)*(1/10)/n^3 = -((1/5)/n^3) by ring]
    nlinarith [sq_nonneg n]
  · have hb : (1/3:ℝ)≤n := le_of_lt (lt_of_not_ge ht)
    have hb2 : (1/3:ℝ)^2≤n^2 := by gcongr
    have hq : -(2:ℝ)*(1/10)/n^3≤0 := div_nonpos_of_nonpos_of_nonneg (by norm_num) hn3.le
    nlinarith

/-- An additive dust density M*n changes the slope, leaving curvature fixed. -/
theorem dust_cannot_cure {n M : ℝ} (hn : 0<n) (hh : 0<slope 1 1 1 (1/10) n+M) :
    n*curvature 1 1 1 (1/10) n/(slope 1 1 1 (1/10) n+M)<0 :=
  div_neg_of_neg_of_pos (mul_neg_of_pos_of_neg hn (benchmark_concavity hn)) hh

def jet (p h b X : ℝ) : ℝ := p+h*(X-1/2)+b/2*(X-1/2)^2

theorem jet_derivative (p h b X : ℝ) :
    HasDerivAt (jet p h b) (h+b*(X-1/2)) X := by
  have d := (hasDerivAt_id X).sub (hasDerivAt_const X (1/2:ℝ))
  have j := ((hasDerivAt_const X p).add (d.const_mul h)).add ((d.pow 2).const_mul (b/2))
  apply j.congr_deriv
  simp
  ring

theorem jet_stress (p h b : ℝ) :
    jet p h b (1/2)=p ∧ 2*(1/2:ℝ)*h-jet p h b (1/2)=h-p := by
  unfold jet; constructor <;> ring

theorem freely_chosen_speed {h s : ℝ} (hh : h≠0) (hs : s≠0) :
    h/(h+h*(1/s-1))=s := by field_simp; ring

theorem kinetic_positive {h s : ℝ} (hh : 0<h) (hs : 0<s) :
    0<h+h*(1/s-1) := by
  have e : h+h*(1/s-1)=h/s := by ring
  rw [e]; exact div_pos hh hs

theorem clock_equation (pd hd H h : ℝ) (continuity : hd-pd+3*H*h=0) :
    hd+3*H*h-pd=0 := by linarith

theorem intrinsic_pressure (s d : ℝ) : s*d-(-2)*d=(s+2)*d := by ring

theorem cold_equation (Ddot y ydot : ℝ) (h : ydot=Ddot-6*y) :
    ydot+6*y=Ddot := by linarith

theorem cold_integrating_factor (a y ydot Ddot : ℝ) (h : ydot+6*y=Ddot) :
    6*a^6*y+a^6*ydot=a^6*Ddot := by rw [← h]; ring

theorem homogeneous_scale (lambda C D n : ℝ) :
    residual (lambda*C) (lambda*D) n=lambda*residual C D n := by unfold residual; ring

theorem rods_homogeneous (F gradient : ℝ) : F+gradient*0=F := by ring

theorem rods_difference (g1 g2 k mode F : ℝ) :
    (F-g1*k^2*mode)-(F-g2*k^2*mode)=(g2-g1)*k^2*mode := by ring

theorem quartic_band {t : ℝ} (ht : 2<t) : 16≤4*(t-1)^2/(t-2) := by
  apply (le_div_iff₀ (by linarith : 0<t-2)).2
  nlinarith [sq_nonneg (t-3)]

theorem quartic_peak (t : ℝ) : 2*t-t^2≤1 := by nlinarith [sq_nonneg (t-1)]

theorem quartic_short_interval {t : ℝ} (ht : 0<t-2) (phase : t-2≤1) :
    2<t ∧ t≤3 := by constructor <;> linarith

theorem turnover_slope_certificate (A B C D t : ℝ) (ht : t≠0)
    (hD : D*(1+t+t^2+t^3) = A*t^3+B*t^4+C*t*(1+t+t^2)) :
    slope A B C D t*t*(1+t+t^2+t^3) =
      (1-t)*(A*t^2*(t^2+2*t+3)+B*t^3*(t^3+2*t^2+3*t+4)+C*(3*t^2+2*t+1)) := by
  unfold slope
  field_simp
  linear_combination (3*t^4+1)*hD

theorem turnover_positive {A B C D t : ℝ} (ha : 0<A) (hb : 0<B) (hc : 0<C)
    (ht : 0<t) (h1 : t<1) (hD : D*(1+t+t^2+t^3)=A*t^3+B*t^4+C*t*(1+t+t^2)) :
    0<slope A B C D t := by
  have cert := turnover_slope_certificate A B C D t ht.ne' hD
  have rhs : 0<(1-t)*(A*t^2*(t^2+2*t+3)+B*t^3*(t^3+2*t^2+3*t+4)+C*(3*t^2+2*t+1)) :=
    mul_pos (sub_pos.mpr h1) (by positivity)
  rw [← cert] at rhs
  by_contra! hx
  exact (not_lt_of_ge (mul_nonpos_of_nonpos_of_nonneg (mul_nonpos_of_nonpos_of_nonneg hx ht.le)
    (by positivity))) rhs

theorem regular_local_counterexample :
    0<full (1/1000) 1000 (1/1000) (12514/138875) (101/1000) ∧
    0<slope (1/1000) 1000 (1/1000) (12514/138875) (101/1000) ∧
    0<(101/1000)*curvature (1/1000) 1000 (1/1000) (12514/138875) (101/1000)/
      slope (1/1000) 1000 (1/1000) (12514/138875) (101/1000) ∧
    (101/1000)*curvature (1/1000) 1000 (1/1000) (12514/138875) (101/1000)/
      slope (1/1000) 1000 (1/1000) (12514/138875) (101/1000)<1 := by
  norm_num [full,slope,curvature]

/-- Two sectors sharing clocks and rods. A common rescaling cannot change their
speed ratio. Deriving the kinetic coefficients is an independent physical task. -/
theorem rods_speed_ratio (kg km : ℝ) {l t sg sm : ℝ} (hl : l≠0) (ht : t≠0)
    (hg : sg≠0) (hm : sm≠0) (hk : km≠0) :
    ((l*sg*kg)/(t*sg))/((l*sm*km)/(t*sm))=kg/km := by field_simp

theorem growth_index_bound {f : ℝ} (h0 : 0≤f) (h1 : f≤1) :
    0≤f/(6+f) ∧ f/(6+f)≤1/7 := by
  constructor
  · exact div_nonneg h0 (by linarith)
  · apply (div_le_iff₀ (by linarith : 0<6+f)).2; linarith

/-- In ordinary GR compare identical local matter states and a uniform vacuum
density shift J. Geodesic-deviation coefficient is expressed in units 4πG/3. -/
theorem vacuum_tidal_response (rho p J : ℝ) :
    -((rho+J)+3*(p-J))-(-(rho+3*p))=2*J := by ring

/-- A relative change in the clustering source can be absorbed into a freely
varying effective gravitational coupling, conditional on slip-free linear GR
light and dust equations and fixed background and matter perturbation. -/
theorem gravity_source_degeneracy {m e : ℝ} (hm : m≠0) :
    (1+e/m)*m=m+e := by field_simp

end OcticFluid
#print axioms OcticFluid.residual_deriv
#print axioms OcticFluid.residual_second
#print axioms OcticFluid.isentropic_pressure
#print axioms OcticFluid.positive_enthalpy
#print axioms OcticFluid.barotropic_speed
#print axioms OcticFluid.full_derivative
#print axioms OcticFluid.full_second
#print axioms OcticFluid.bounce_density
#print axioms OcticFluid.bounce_enthalpy
#print axioms OcticFluid.nondegenerate_bounce
#print axioms OcticFluid.benchmark_concavity
#print axioms OcticFluid.dust_cannot_cure
#print axioms OcticFluid.jet_derivative
#print axioms OcticFluid.jet_stress
#print axioms OcticFluid.freely_chosen_speed
#print axioms OcticFluid.kinetic_positive
#print axioms OcticFluid.clock_equation
#print axioms OcticFluid.intrinsic_pressure
#print axioms OcticFluid.cold_equation
#print axioms OcticFluid.cold_integrating_factor
#print axioms OcticFluid.homogeneous_scale
#print axioms OcticFluid.rods_homogeneous
#print axioms OcticFluid.rods_difference
#print axioms OcticFluid.quartic_band
#print axioms OcticFluid.quartic_peak
#print axioms OcticFluid.quartic_short_interval
#print axioms OcticFluid.turnover_slope_certificate
#print axioms OcticFluid.turnover_positive
#print axioms OcticFluid.regular_local_counterexample
#print axioms OcticFluid.rods_speed_ratio
#print axioms OcticFluid.growth_index_bound
#print axioms OcticFluid.vacuum_tidal_response
#print axioms OcticFluid.gravity_source_degeneracy
