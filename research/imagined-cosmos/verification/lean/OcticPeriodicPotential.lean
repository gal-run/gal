import Mathlib

/-!
Use energy-density units for C, D, and the conserved dust and radiation coefficients.
The field is canonical, monotone and the background is flat. Primes on the potential
are field derivatives. Local differential assumptions are stated on the trajectory.
-/

noncomputable section
open Filter
open scoped Topology

namespace OcticPeriodicPotential

/-- Differentiating v² = D a³ along a rolling trajectory fixes its acceleration. -/
theorem rolling {v a : ℝ → ℝ} {t D H dv : ℝ}
    (hv : HasDerivAt v dv t) (ha : HasDerivAt a (a t * H) t) (hne : v t ≠ 0)
    (he : (fun s => (v s)^2) =ᶠ[𝓝 t] (fun s => D * (a s)^3)) :
    dv = 3 / 2 * H * v t := by
  have he0 : (v t)^2 = D * (a t)^3 := he.eq_of_nhds
  have hd := (hv.pow 2).unique (((ha.pow 3).const_mul D).congr_of_eventuallyEq he)
  apply mul_left_cancel₀ hne
  linear_combination hd / 2 - (3 * H / 2) * he0

theorem gradient_from_kg {v H grad dv : ℝ}
    (hkg : dv + 3*H*v + grad = 0) (hr : dv = 3/2*H*v) :
    grad = -(9/2)*(H*v) := by linarith

/-- Differentiate the homogeneous Klein–Gordon gradient with respect to proper time. -/
theorem potential_curvature {grad phi v H : ℝ → ℝ} {t Hdot curvature : ℝ}
    (hp : HasDerivAt phi (v t) t) (hg : HasDerivAt grad curvature (phi t))
    (hh : HasDerivAt H Hdot t) (hv : HasDerivAt v (3/2*H t*v t) t)
    (hne : v t ≠ 0)
    (he : (fun s => grad (phi s)) =ᶠ[𝓝 t] (fun s => -(9/2)*(H s*v s))) :
    curvature = -(9/2)*(Hdot+3/2*(H t)^2) := by
  have hd := (hg.comp t hp).unique (((hh.mul hv).const_mul (-(9/2 : ℝ))).congr_of_eventuallyEq he)
  apply mul_right_cancel₀ hne
  linear_combination hd

/-- x is D a³; dust and rad are the instantaneous fluid densities. -/
theorem curvature_from_friedmann {M2 H Hd C x dust rad curvature : ℝ}
    (hf : 3*M2*H^2 = C-x+dust+rad)
    (hr : 2*M2*Hd = -(x+dust+4*rad/3))
    (hc : curvature = -(9/2)*(Hd+3/2*H^2)) :
    4*M2*curvature = 9*(-C+2*x+rad/3) := by
  rw [hc]
  linear_combination -9*hr - 9*hf

/-- On the background, x grows as a³ and radiation dilutes as a⁻⁴. -/
theorem curvature_rate {curv phi x rad : ℝ → ℝ} {t H v third M2 C : ℝ}
    (hp : HasDerivAt phi v t) (hc : HasDerivAt curv third (phi t))
    (hx : HasDerivAt x (3*H*x t) t) (hr : HasDerivAt rad (-4*H*rad t) t)
    (he : (fun s => 4*M2*curv (phi s)) =ᶠ[𝓝 t] (fun s => 9*(-C+2*x s+rad s/3))) :
    4*M2*third*v = 9*H*(6*x t-4*rad t/3) := by
  have hl := (hc.comp t hp).const_mul (4*M2)
  have hsum := (((hx.const_mul 2).const_add (-C)).add (hr.div_const 3)).const_mul 9
  have h := hl.unique (hsum.congr_of_eventuallyEq he)
  linear_combination h

theorem cosine_range {H v M2 k third grad rad : ℝ}
    (hh : H ≠ 0) (hs : grad = -(9/2)*(H*v)) (hcos : third = -k*grad)
    (hrate : 4*M2*third*v = 9*H*(6*v^2-4*rad/3)) :
    3*v^2*(M2*k-3) = -2*rad := by
  rw [hcos, hs] at hrate
  apply mul_left_cancel₀ hh
  linear_combination hrate / 6

theorem epoch_range {a D r b : ℝ} (ha : a ≠ 0)
    (h : 3*(D*a^3)*b = -2*(r/a^4)) :
    (3*D*b)*a^7 = -2*r := by
  field_simp [ha] at h
  linear_combination h

/-- u and w are the seventh powers of two distinct positive scale factors. -/
theorem two_epoch_obstruction {u w D r b : ℝ} (huw : u ≠ w) (hr : 0 < r)
    (hu : (3*D*b)*u = -2*r) (hw : (3*D*b)*w = -2*r) : False := by
  have h : (3*D*b)*(u-w) = 0 := by rw [mul_sub, hu, hw]; ring
  have hzero := (mul_eq_zero.mp h).resolve_right (sub_ne_zero.mpr huw)
  rw [hzero, zero_mul] at hu
  linarith

theorem dust_range {x M2 k : ℝ} (hx : x ≠ 0) (h : 3*x*(M2*k-3) = 0) :
    M2*k = 3 := by
  have hn : 3*x ≠ 0 := mul_ne_zero (by norm_num) hx
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left hn)

theorem dust_offset {C x U : ℝ}
    (h : -3*((C-3*x/2)-U) = (9/4)*(-C+2*x)) : C = 4*U := by linarith

/-- (V-U)² + f² V'² is the squared cosine amplitude. The dust product x*dust = D*m. -/
theorem dust_amplitude (C x dust : ℝ) :
    (C-3*x/2-C/4)^2 + (9/4)*x*(C-x+dust) = 9*C^2/16+9*x*dust/4 := by ring

theorem dust_inverse {C D m U A : ℝ} (hm : m ≠ 0) (hu : C = 4*U)
    (hA : A^2 = 9*C^2/16+9*D*m/4) :
    C = 4*U ∧ D = 4*(A^2-9*U^2)/(9*m) := by
  refine ⟨hu, ?_⟩
  rw [hu] at hA
  apply (eq_div_iff (mul_ne_zero (by norm_num) hm)).2
  linear_combination -4*hA

/-- A conventional single cosine with its minimum set to zero has A² = U². -/
theorem zero_minimum_excluded {C D m U A : ℝ} (hm : 0 < m) (hD : 0 < D)
    (hu : C = 4*U) (hA : A^2 = 9*C^2/16+9*D*m/4) (hz : A^2 = U^2) : False := by
  rw [hu, hz] at hA
  nlinarith [mul_pos hD hm, sq_nonneg U]

/-- The third field derivative of a genuine single cosine obeys the fixed-range identity. -/
theorem cosine_derivatives (U A omega phase phi : ℝ) :
    HasDerivAt (fun y => U + A * Real.cos (omega * (y-phase)))
      (-A*omega*Real.sin (omega*(phi-phase))) phi ∧
    HasDerivAt (fun y => -A*omega*Real.sin (omega*(y-phase)))
      (-A*omega^2*Real.cos (omega*(phi-phase))) phi ∧
    HasDerivAt (fun y => -A*omega^2*Real.cos (omega*(y-phase)))
      (-(omega^2)*(-A*omega*Real.sin (omega*(phi-phase)))) phi := by
  have htheta : HasDerivAt (fun y : ℝ => omega*(y-phase)) omega phi := by
    simpa using (((hasDerivAt_id phi).sub_const phase).const_mul omega)
  constructor
  · convert ((htheta.cos.const_mul A).const_add U) using 1
    ring
  constructor
  · convert (htheta.sin.const_mul (-A*omega)) using 1
    ring
  · convert (htheta.cos.const_mul (-A*omega^2)) using 1
    ring

/-- Exact local phase compatibility of the rolling dust branch with the inferred cosine. -/
theorem dust_phase_circle {C D m x dust H v M2 A f : ℝ} (hA : A ≠ 0)
    (hx : v^2 = x) (hf : 3*f^2 = M2) (hF : 3*M2*H^2 = C-x+dust)
    (hprod : x*dust = D*m) (hamp : A^2 = 9*C^2/16+9*D*m/4) :
    ((C-3*x/2-C/4)/A)^2 + ((9/2)*f*H*v/A)^2 = 1 := by
  have hs : ((9/2)*f*H*v)^2 = (9/4)*x*(C-x+dust) := by
    calc
      _ = (9/4)*(3*f^2)*(3*H^2)*v^2 := by ring
      _ = (9/4)*x*(3*M2*H^2) := by rw [hf,hx]; ring
      _ = _ := by rw [hF]
  have hnum : 9*C^2/16+9*x*dust/4 = A^2 := by
    linear_combination (9/4)*hprod - hamp
  rw [div_pow, div_pow, ← add_div, hs, dust_amplitude, hnum]
  exact div_self (pow_ne_zero 2 hA)

/-- Even the best constant leaves at least half the two-epoch discrepancy. -/
theorem fixed_range_error (u w fixed : ℝ) :
    |u-w|/2 ≤ max |u-fixed| |w-fixed| := by
  have h := abs_sub_le u fixed w
  rw [abs_sub_comm fixed w] at h
  linarith [le_max_left |u-fixed| |w-fixed|, le_max_right |u-fixed| |w-fixed|]

/-- The midpoint attains the lower bound on the maximum of the two endpoint errors. -/
theorem fixed_range_midpoint (u w : ℝ) :
    max |u-(u+w)/2| |w-(u+w)/2| = |u-w|/2 := by
  rw [show u-(u+w)/2 = (u-w)/2 by ring, show w-(u+w)/2 = -((u-w)/2) by ring,
      abs_neg, max_self, abs_div]
  norm_num

/-- If the physical interval extends into radiation domination, any globally bounded
field slope limits how far toward small scale factor this exact trajectory can extend. -/
theorem slope_bound {a M2 H v g D r S2 : ℝ} (ha : 0 < a) (hD : 0 ≤ D)
    (hM : 0 < M2) (hkin : v^2 = D*a^3) (hg : g = -(9/2)*(H*v))
    (hf : r ≤ 3*M2*H^2*a^4) (hbound : g^2 ≤ S2) :
    27*D*r ≤ 4*M2*a*S2 := by
  calc
    27*D*r ≤ 27*D*(3*M2*H^2*a^4) := mul_le_mul_of_nonneg_left hf (by positivity)
    _ = 4*M2*a*g^2 := by rw [hg]; ring_nf; rw [hkin]; ring
    _ ≤ _ := mul_le_mul_of_nonneg_left hbound (by positivity)

/-- Compare two matched dust trajectories after shifting only the microscopic offset.
Both must separately satisfy the rolling-branch conditions for physical use. -/
theorem rematched_offset {U A m shift : ℝ} (hm : m ≠ 0) :
    (4*(U+shift)-4*(A^2-9*(U+shift)^2)/(9*m)) -
      (4*U-4*(A^2-9*U^2)/(9*m)) = 4*shift*(1+(2*U+shift)/m) := by
  field_simp [hm]
  ring

/-- At the same initial field, velocity, dust and radiation, only the energy shifts. -/
theorem fixed_state_offset {M2 Hsq HsqNew total shift : ℝ} (hM : M2 ≠ 0)
    (h : 3*M2*Hsq = total) (hNew : 3*M2*HsqNew = total+shift) :
    HsqNew-Hsq = shift/(3*M2) := by
  apply (eq_div_iff (mul_ne_zero (by norm_num) hM)).2
  linear_combination hNew - h

end OcticPeriodicPotential

#print axioms OcticPeriodicPotential.rolling
#print axioms OcticPeriodicPotential.gradient_from_kg
#print axioms OcticPeriodicPotential.potential_curvature
#print axioms OcticPeriodicPotential.curvature_from_friedmann
#print axioms OcticPeriodicPotential.curvature_rate
#print axioms OcticPeriodicPotential.cosine_range
#print axioms OcticPeriodicPotential.epoch_range
#print axioms OcticPeriodicPotential.two_epoch_obstruction
#print axioms OcticPeriodicPotential.dust_range
#print axioms OcticPeriodicPotential.dust_offset
#print axioms OcticPeriodicPotential.dust_amplitude
#print axioms OcticPeriodicPotential.dust_inverse
#print axioms OcticPeriodicPotential.zero_minimum_excluded

#print axioms OcticPeriodicPotential.cosine_derivatives
#print axioms OcticPeriodicPotential.dust_phase_circle
#print axioms OcticPeriodicPotential.fixed_range_error
#print axioms OcticPeriodicPotential.fixed_range_midpoint
#print axioms OcticPeriodicPotential.slope_bound

#print axioms OcticPeriodicPotential.rematched_offset
#print axioms OcticPeriodicPotential.fixed_state_offset
