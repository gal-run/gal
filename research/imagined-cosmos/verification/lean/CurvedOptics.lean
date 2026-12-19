import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Tactic

/-! Curvature changes both the radial dynamics and the transverse light-ray distance. -/
namespace CurvedOptics
open Set

/-- Add the lapse and scale-factor equations after multiplying each by a^4.
The auxiliary radiation constant and the ordinary radiation cancel. -/
theorem optical_trace (a H Acc k g J D R b u : ℝ) (ha : 0 < a)
    (fried : a^4*H^2+k*a^2=g*a^2/u^2+J/6+D*a+R+b*a^4)
    (pressure : 2*a^3*Acc+a^4*H^2+k*a^2=g*a^2/u^2-J/6-R+3*b*a^4) :
    a^3*H^2+a^2*Acc=D/2+2*b*a^3+g*a/u^2-k*a := by
  apply mul_left_cancel₀ (ne_of_gt ha)
  linear_combination (1/2:ℝ)*fried+(1/2:ℝ)*pressure

/-- Normalize by a high radial distance and eliminate the shared horizon scale.
Both the foreground bound and the pair's own distance enter the same inequality. -/
theorem coupled_pair (x r w e d u : ℝ) (he : 0≤e) (hd : 0≤d) (hs : 0<d+e)
    (shape : x-r≤2*w+e*u) (separation : d*u≤1-x+2*w) :
    x≤r+2*w+(1-r)*e/(d+e) := by
  have h1 := mul_le_mul_of_nonneg_left shape hd
  have h2 := mul_le_mul_of_nonneg_left separation he
  calc
    x ≤ ((r+2*w)*(d+e)+(1-r)*e)/(d+e) :=
      (le_div_iff₀ hs).mpr (by nlinarith only [h1,h2])
    _ = r+2*w+(1-r)*e/(d+e) := by
      field_simp

/-- A Jacobi distance S obeys S'' = -k S. Its ratio derivative has a Wronskian
whose derivative has an exact, curvature-dependent sign. -/
theorem wronskian_derivative (S C : ℝ→ℝ) (k r x : ℝ)
    (hS : ∀ t, HasDerivAt S (C t) t) (hC : ∀ t, HasDerivAt C (-k*S t) t) :
    HasDerivAt (fun y => r*C (r*y)*S y-S (r*y)*C y)
      (k*(1-r^2)*S (r*x)*S x) x := by
  have hr : HasDerivAt (fun t : ℝ => r*t) r x := by simpa using (hasDerivAt_id x).const_mul r
  have left := (((hC (r*x)).comp x hr).const_mul r).mul (hS x)
  have right := ((hS (r*x)).comp x hr).mul (hC x)
  convert left.sub right using 1
  · rfl
  · dsimp
    ring

theorem signed_wronskian_nonneg (S C : ℝ→ℝ) (k r U : ℝ)
    (hr : 0≤r) (hr1 : r≤1) (hU : 0≤U) (hz : S 0=0)
    (hn : ∀ t, 0≤t → t≤U → 0≤S t)
    (hS : ∀ t, HasDerivAt S (C t) t) (hC : ∀ t, HasDerivAt C (-k*S t) t) :
    0≤k*(r*C (r*U)*S U-S (r*U)*C U) := by
  let F := fun t => k*(r*C (r*t)*S t-S (r*t)*C t)
  have hd (t : ℝ) : HasDerivAt F (k*(k*(1-r^2)*S (r*t)*S t)) t :=
    (wronskian_derivative S C k r t hS hC).const_mul k
  have hm : MonotoneOn F (Icc 0 U) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc ..)
    · exact fun t _ => (hd t).continuousAt.continuousWithinAt
    · exact fun t _ => (hd t).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' : t∈Icc 0 U := interior_subset ht
      rw [(hd t).deriv]
      have ha := hn (r*t) (mul_nonneg hr ht'.1) (le_trans (mul_le_of_le_one_left ht'.1 hr1) ht'.2)
      have hb := hn t ht'.1 ht'.2
      have hc : 0≤1-r^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr hr1) (add_nonneg hr zero_le_one)]
      nlinarith only [mul_nonneg (mul_nonneg (mul_nonneg (sq_nonneg k) hc) ha) hb]
  have h := hm ⟨le_rfl,hU⟩ ⟨hU,le_rfl⟩ hU
  simpa [F,hz] using h

/-- The signed distance ratio is monotone throughout a caustic-free interval. -/
theorem signed_ratio_order (S C : ℝ→ℝ) (k r x y : ℝ)
    (hr : 0≤r) (hr1 : r≤1) (hx : 0<x) (hxy : x≤y) (hz : S 0=0)
    (hp : ∀ t, 0<t → t≤y → 0<S t)
    (hS : ∀ t, HasDerivAt S (C t) t) (hC : ∀ t, HasDerivAt C (-k*S t) t) :
    k*(S (r*x)/S x) ≤ k*(S (r*y)/S y) := by
  let F := fun t => k*(S (r*t)/S t)
  have hd (t : ℝ) (ht : t∈Icc x y) : HasDerivAt F
      (k*((r*C (r*t)*S t-S (r*t)*C t)/(S t)^2)) t := by
    have hs : S t≠0 := (hp t (lt_of_lt_of_le hx ht.1) ht.2).ne'
    have ht0 : HasDerivAt (fun v : ℝ => r*v) r t := by simpa using (hasDerivAt_id t).const_mul r
    convert ((((hS (r*t)).comp t ht0).div (hS t) hs).const_mul k) using 1
    · rfl
    · dsimp
      ring
  have hm : MonotoneOn F (Icc x y) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc ..)
    · exact fun t ht => (hd t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hd t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' : t∈Icc x y := interior_subset ht
      rw [(hd t ht').deriv]
      have hW := signed_wronskian_nonneg S C k r t hr hr1 (le_trans hx.le ht'.1) hz (by
        intro v hv hvt
        rcases hv.eq_or_lt with e|e
        · simp [← e,hz]
        · exact (hp v e (le_trans hvt ht'.2)).le) hS hC
      simpa only [← mul_div_assoc] using div_nonneg hW (sq_nonneg (S t))
  exact hm ⟨le_rfl,hxy⟩ ⟨hxy,le_rfl⟩ hxy

theorem sine_ratio (r x y : ℝ) (hr : 0≤r) (hr1 : r≤1) (hx : 0<x) (hxy : x≤y)
    (hy : y<Real.pi) :
    Real.sin (r*x)/Real.sin x ≤ Real.sin (r*y)/Real.sin y := by
  have h := signed_ratio_order Real.sin Real.cos 1 r x y hr hr1 hx hxy Real.sin_zero
    (fun t ht hty => Real.sin_pos_of_pos_of_lt_pi ht (lt_of_le_of_lt hty hy)) Real.hasDerivAt_sin
    (fun t => by simpa using Real.hasDerivAt_cos t)
  simpa using h

theorem sinh_ratio (r x y : ℝ) (hr : 0≤r) (hr1 : r≤1) (hx : 0<x) (hxy : x≤y) :
    Real.sinh (r*y)/Real.sinh y ≤ Real.sinh (r*x)/Real.sinh x := by
  have h := signed_ratio_order Real.sinh Real.cosh (-1) r x y hr hr1 hx hxy Real.sinh_zero
    (fun _ ht _ => Real.sinh_pos_iff.mpr ht) Real.hasDerivAt_sinh
    (fun t => by simpa using Real.hasDerivAt_cosh t)
  simpa using h

end CurvedOptics
#print axioms CurvedOptics.optical_trace
#print axioms CurvedOptics.coupled_pair
#print axioms CurvedOptics.wronskian_derivative
#print axioms CurvedOptics.signed_wronskian_nonneg
#print axioms CurvedOptics.signed_ratio_order
#print axioms CurvedOptics.sine_ratio
#print axioms CurvedOptics.sinh_ratio
