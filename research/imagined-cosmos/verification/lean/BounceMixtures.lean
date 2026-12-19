import Mathlib

/-! Volume averaging on a synchronous family of regular bounces. The proper clock
and the homogeneous Friedmann inverse use the same time units throughout. -/
noncomputable section
open scoped BigOperators
namespace BounceMixtures

def slope (A B C D : ℝ) := A+B+3*C-4*D
def acceleration (A B C D x : ℝ) :=
  (9/2)*((A-B+C-D)/x^2+2*B/x^3+2*C*x-3*D*x^2)
def j2 (A B C D : ℝ) := (9/2)*slope A B C D
def j4 (A B C D : ℝ) := -9*(A+2*B+2*D)*j2 A B C D
def j6 (A B C D : ℝ) :=
  (-9*(A+2*B+2*D))^2*j2 A B C D+
  3*((9/2)*(6*A+18*B+6*C-12*D))*(j2 A B C D)^2

theorem acceleration_at_bounce (A B C D : ℝ) : acceleration A B C D 1=j2 A B C D := by
  unfold acceleration j2 slope
  ring

/-- The acceleration is G(x). Its derivatives at the bounce are fixed by the
polynomial numerator of x^3 G(x). This identity is valid off the bounce as well. -/
theorem cleared_acceleration {x : ℝ} (hx : x ≠ 0) (A B C D : ℝ) :
    2*x^3*acceleration A B C D x =
      9*((A-B+C-D)*x+2*B+2*C*x^4-3*D*x^5) := by
  unfold acceleration
  field_simp [hx]

/-- Taylor remainder after clearing an everywhere nonzero denominator near x=1. -/
theorem acceleration_jet (A B C D h : ℝ) :
    let c0 := j2 A B C D
    let c1 := -9*(A+2*B+2*D)
    let c2 := (9/2)*(6*A+18*B+6*C-12*D)
    ∃ rem : ℝ, 9*((A-B+C-D)*(1+h)+2*B+2*C*(1+h)^4-3*D*(1+h)^5)
       -2*(1+h)^3*(c0+c1*h+c2*h^2/2)=h^3*rem := by
  dsimp [j2,slope]
  refine ⟨-36*A-144*B-36*C+36*D
    + h*(-63*A-207*B-63*C+63*D)
    + h^2*(-27*A-81*B-27*C+27*D), ?_⟩
  ring

theorem fourth_and_sixth_jet (a b c : ℝ) :
    let fourth := b*a
    let sixth := b*fourth+3*c*a^2
    24*(b*fourth/24+c*(a/2)^2/2)=sixth := by dsimp; ring

def curvature2 (u v : ℝ) := 2*v-(10/3)*u^2
def curvature4 (u v w : ℝ) := 2*w+28*u^3-(58/3)*u*v

theorem same_lower_curvatures {u v w w' : ℝ} :
    curvature4 u v w-curvature4 u v w'=2*(w-w') := by unfold curvature4; ring

variable {ι : Type*} [Fintype ι]

def avg (weight f : ι → ℝ) := ∑ i, weight i*f i
def cov (weight f g : ι → ℝ) := avg weight (fun i => f i*g i)-avg weight f*avg weight g
def variance (weight f : ι → ℝ) := avg weight (fun i => f i^2)-(avg weight f)^2

theorem octic_null (w s k d : ι → ℝ) (e : ℝ)
    (fit : avg w s * (avg w k+2*e) = avg w (fun i => s i*(k i+2*d i))) :
    2*avg w s*e-cov w s k = 2*avg w (fun i => s i*d i) := by
  have split : avg w (fun i => s i*(k i+2*d i)) =
      avg w (fun i => s i*k i)+2*avg w (fun i => s i*d i) := by
    unfold avg
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    ring
  unfold cov
  linarith only [show avg w s*avg w k+2*avg w s*e =
      avg w (fun i => s i*k i)+2*avg w (fun i => s i*d i) by rw [← split, ← fit]; ring]

theorem positive_signal_iff (w s d : ι → ℝ) (hw : ∀ i, 0<w i)
    (hs : ∀ i, 0<s i) (hd : ∀ i, 0≤d i) :
    0<2*avg w (fun i => s i*d i) ↔ ∃ i, 0<d i := by
  constructor
  · contrapose!
    intro h
    have zero : ∀ i, d i=0 := fun i => le_antisymm (h i) (hd i)
    simp [avg,zero]
  · rintro ⟨i,hi⟩
    have pos : 0<avg w (fun j => s j*d j) := by
      apply Finset.sum_pos'
      · intro j _
        exact mul_nonneg (hw j).le (mul_nonneg (hs j).le (hd j))
      · exact ⟨i,Finset.mem_univ i,mul_pos (hw i) (mul_pos (hs i) hi)⟩
    linarith

theorem constant_calibration (w s : ι → ℝ) (k : ℝ) (hw : avg w (fun _ => 1)=1) :
    cov w s (fun _ => k)=0 := by
  have hz : (∑ i, w i)=1 := by simpa [avg] using hw
  simp only [cov,avg,← mul_assoc,← Finset.sum_mul,hz,one_mul,sub_self]

theorem time_slice_bias {s eProper eScalar varS : ℝ} (hs : 0<s)
    (rel : s*(eProper-eScalar)=varS) (hv : 0≤varS) : eScalar≤eProper := by
  by_contra! h
  have hn := mul_neg_of_pos_of_neg hs (sub_neg.mpr h)
  linarith

theorem positive_despite_calibration_error {s e covSK bound signal : ℝ}
    (cal : |covSK|≤bound) (test : bound<2*s*e) (eqn : signal=2*s*e-covSK) : 0<signal := by
  linarith [(abs_le.mp cal).2]

/-- The cubic Jensen residual admits a nonnegative pointwise representation. -/
theorem cubic_residual (u m : ℝ) : u^3-m^3-3*m^2*(u-m)=(u-m)^2*(u+2*m) := by ring

theorem sextic_sixth_gap (A B C : ℝ) :
    j6 A B C 0 = (9*(A+2*B))^2*j2 A B C 0+
       6*(j2 A B C 0)^3+(54*A+216*B)*(j2 A B C 0)^2 := by
  unfold j6 j2 slope
  ring

theorem sixth_gap_bound {uMean m2 m3 A B varianceU : ℝ}
    (hj : 2*uMean*varianceU ≤ m3-uMean^3)
    (h2 : m2-uMean^2=varianceU) :
    (24*uMean+108*A+432*B)*varianceU ≤
      12*(m3-uMean^3)+(108*A+432*B)*(m2-uMean^2) := by
  rw [h2]
  linarith

theorem fixed_first {p d g0 g h : ℝ} (hp : p≠0)
    (same : 3*p*g-4*d*h=3*p*g0) : g=g0+4*d*h/(3*p) := by
  field_simp [hp]
  linarith

theorem second_branches {lin quad h : ℝ} (hq : quad ≠ 0) :
    h*(lin+quad*h)=0 ↔ h=0 ∨ h= -lin/quad := by
  rw [mul_eq_zero]
  constructor
  · rintro (h0|h1)
    · exact Or.inl h0
    · right; apply (eq_div_iff hq).2; linarith
  · rintro (h0|h1)
    · exact Or.inl h0
    · right; linarith [(eq_div_iff hq).1 h1]

theorem avg_add (w f g : ι → ℝ) :
    avg w (fun i => f i + g i) = avg w f + avg w g := by
  simp only [avg,mul_add,Finset.sum_add_distrib]

theorem avg_sub (w f g : ι → ℝ) :
    avg w (fun i => f i - g i) = avg w f - avg w g := by
  simp only [avg,mul_sub,Finset.sum_sub_distrib]

theorem avg_mul_const (w f : ι → ℝ) (a : ℝ) :
    avg w (fun i => f i*a) = avg w f*a := by
  simp only [avg,Finset.sum_mul,mul_assoc]

theorem curvature_cubic_bound (w u : ι → ℝ) (hw : ∀ i, 0 ≤ w i) (hu : ∀ i, 0 ≤ u i) :
    2*avg w u*variance w u ≤ avg w (fun i => u i^3) - (avg w u)^3 := by
  let m := avg w u
  have hp : (fun i => (u i-m)^2*u i) =
      (fun i => (u i^3-u i^2*(2*m))+u i*m^2) := by funext i; ring
  have nn : 0 ≤ avg w (fun i => (u i-m)^2*u i) := by
    exact Finset.sum_nonneg fun i _ => mul_nonneg (hw i) (mul_nonneg (sq_nonneg _) (hu i))
  rw [hp,avg_add,avg_sub,avg_mul_const,avg_mul_const] at nn
  dsimp [m] at nn
  unfold variance
  linarith

def inverseD (k u v : ℝ) := (-v/(9*u)-k)/2

theorem relational_slice_shift {s varianceS vp : ℝ} (hs : s ≠ 0) (k : ℝ) :
    inverseD k (9/2*s) (vp+81*varianceS) =
      inverseD k (9/2*s) vp - varianceS/s := by
  unfold inverseD
  field_simp [hs]
  ring

/-- Once the fourth derivative is converted using the lapse on each cell,
common scalar time has an additional four times the variance of volume accelerations. -/
theorem lapse_average (w b u : ι → ℝ) :
    (avg w b-4*(avg w u)^2) - avg w (fun i => b i-(u i)^2*4)
      = 4*variance w u := by
  rw [avg_sub,avg_mul_const]
  unfold variance
  ring

/-- At known local calibrations a second curvature measurement reduces to a
quadratic in the common stabilizing coupling. Its roots need not be unique. -/
theorem averaged_branch_polynomial (w s k d ell : ι → ℝ) (h : ℝ) :
    avg w (fun i => (s i+h*ell i)*(k i+2*d i*h))-avg w (fun i => s i*k i) =
      h*(avg w (fun i => ell i*k i+2*s i*d i)+h*avg w (fun i => 2*ell i*d i)) := by
  have hp : (fun i => (s i+h*ell i)*(k i+2*d i*h)) =
      (fun i => s i*k i + (ell i*k i+2*s i*d i)*h + (2*ell i*d i)*(h*h)) := by
    funext i; ring
  rw [hp,avg_add,avg_add,avg_mul_const,avg_mul_const]
  ring

def witness (f : ℝ → ℝ → ℝ → ℝ → ℝ) (g h : ℝ) :=
    (f (4/9) (4/9) (4*g/27) (h/9)+2*f (16/9) (64/9) (64*g/27) (32*h/9))/3

theorem rival_jets :
    witness j2 (1/2) 0 = 39 ∧
    witness j2 (225957/1984) (114213/1984) = 39 ∧
    witness j4 (1/2) 0 = -5396 ∧
    witness j4 (225957/1984) (114213/1984) = -5396 ∧
    witness j6 (1/2) 0 = 4890066 ∧
    witness j6 (225957/1984) (114213/1984) = 4302889692483/953312 := by
  norm_num [witness,j6,j4,j2,slope]

theorem rival_curvatures :
    curvature2 39 (-5396) = -15862 ∧
    curvature4 39 (-5396) (4302889692483/953312) -
       curvature4 39 (-5396) 4890066 = -358868906109/476656 ∧
    inverseD (4/3+2*(44/9)) 39 (-5396) = 748/351 := by
  norm_num [curvature2,curvature4,inverseD]

theorem regular_rival :
    0 < slope (4/9) (4/9) ((4/27)*(225957/1984)) ((1/9)*(114213/1984)) ∧
    0 < slope (16/9) (64/9) ((64/27)*(225957/1984)) ((32/9)*(114213/1984)) := by
  norm_num [slope]

/-- Bare couplings can be made weak by increasing occupation in both compared states.
This does not suppress their effective interactions at the bounce. -/
theorem occupancy_scaling {z k L g h : ℝ} (hL : L ≠ 0) :
    k*(g/L^2)*(L*z)^2 = k*g*z^2 ∧ k*(h/L^3)*(L*z)^3=k*h*z^3 := by
  constructor <;> field_simp [hL]

/-- The fourth curvature derivative divided by the cube of the bounce curvature
is unchanged by a constant change of proper-time units. -/
theorem fourth_clock_units {k R R4 : ℝ} (hk : k ≠ 0) (hR : R ≠ 0) :
    (k^6*R4)/(k^2*R)^3 = R4/R^3 := by
  field_simp [hk,hR]

theorem averaged_clock_density (w k : ι → ℝ) (alpha : ℝ) :
    avg w (fun i => k i^2*alpha) - (avg w k)^2*alpha = variance w k*alpha := by
  rw [avg_mul_const]
  unfold variance
  ring

/-- Positive decic extension of H². The sign follows the radial first integral. -/
def interaction (C D E x : ℝ) :=
  C*(1-1/x^3)-D*(x-1/x^3)-E*(x^2-1/x^3)

theorem decic_family {x : ℝ} (hx : x ≠ 0) (C D E : ℝ) :
    interaction (C-5*E/3) (D-5*E/2) E x - interaction C D 0 x =
      -(E*(x-1)^3*(6*x^2+3*x+1))/(6*x^3) := by
  unfold interaction
  field_simp [hx]
  ring

theorem decic_same_jets (C D E : ℝ) :
    3*(C-5*E/3)-4*(D-5*E/2)-5*E = 3*C-4*D ∧
    -12*(C-5*E/3)+12*(D-5*E/2)+10*E = -12*C+12*D := by
  constructor <;> ring

theorem decic_strict_separation {x E : ℝ} (hx : 1<x) (he : 0<E) (C D : ℝ) :
    interaction (C-5*E/3) (D-5*E/2) E x < interaction C D 0 x := by
  have hxpos : 0<x := by linarith
  have hpower : 0<x-1 := sub_pos.mpr hx
  have bracket : 0<6*x^2+3*x+1 := by positivity
  have hpos : 0<E*(x-1)^3*(6*x^2+3*x+1) := by positivity
  have hden : 0<6*x^3 := by positivity
  apply sub_neg.mp
  rw [decic_family hxpos.ne' C D E]
  exact div_neg_of_neg_of_pos (neg_neg_of_pos hpos) hden

theorem doubled_volume_identifies {C D E J : ℝ}
    (test : interaction (C-5*E/3) (D-5*E/2) E 2 - interaction C D 0 2 = J) :
    E= -48*J/31 := by
  rw [decic_family (by norm_num : (2:ℝ) ≠ 0)] at test
  linarith

theorem fitted_fourth_equation (w s k d : ι → ℝ) (e : ℝ) (hs : avg w s ≠ 0)
    (h : inverseD (avg w k) (9/2*avg w s) (-(81/2)*avg w (fun i => s i*(k i+2*d i)))=e) :
    avg w s*(avg w k+2*e)=avg w (fun i => s i*(k i+2*d i)) := by
  unfold inverseD at h
  field_simp [hs] at h
  linarith

theorem expanding_decic_interval {x e : ℝ} (hx : 1<x) (h2 : x ≤ 2)
    (he : 0 ≤ e) (hmax : e ≤ 1/25) :
    0 < interaction (1-5*e/3) (1/10-5*e/2) e x := by
  have xp : 0 < x := by linarith
  have cube : 1 < x^3 := one_lt_pow₀ hx (by norm_num)
  have shape : 0 < 1-1/x^3 := sub_pos.mpr ((div_lt_one (by positivity : 0 < x^3)).2 cube)
  have hx2 : x^2 ≤ 4 := by nlinarith [mul_nonneg (sub_nonneg.mpr h2) (show 0 ≤ x+2 by linarith)]
  have b1 : (1+x)*(1-1/x^3)-(x-1/x^3)=(x^2-1)/x^2 := by field_simp [xp.ne']; ring
  have b2 : (1+x^2)*(1-1/x^3)-(x^2-1/x^3)=(x-1)/x := by field_simp [xp.ne']; ring
  have hs1 : 0 ≤ (x^2-1)/x^2 := by
    apply div_nonneg _ (sq_nonneg _)
    nlinarith [mul_pos (sub_pos.mpr hx) (show 0 < x+1 by linarith)]
  have hs2 : 0 ≤ (x-1)/x := div_nonneg (sub_nonneg.mpr hx.le) xp.le
  have dp : 0 ≤ 1/10-5*e/2 := by linarith
  have lo : 0 < (1-5*e/3)-(1/10-5*e/2)*(1+x)-e*(1+x^2) := by
    have t1 := mul_nonneg dp (sub_nonneg.mpr h2)
    have t2 := mul_nonneg he (sub_nonneg.mpr hx2)
    nlinarith
  have t := mul_pos lo shape
  have l1 := mul_nonneg dp (b1.symm ▸ hs1)
  have l2 := mul_nonneg he (b2.symm ▸ hs2)
  unfold interaction
  nlinarith

end BounceMixtures

#print axioms BounceMixtures.acceleration_at_bounce
#print axioms BounceMixtures.cleared_acceleration
#print axioms BounceMixtures.acceleration_jet
#print axioms BounceMixtures.fourth_and_sixth_jet
#print axioms BounceMixtures.same_lower_curvatures
#print axioms BounceMixtures.octic_null
#print axioms BounceMixtures.positive_signal_iff
#print axioms BounceMixtures.constant_calibration
#print axioms BounceMixtures.time_slice_bias
#print axioms BounceMixtures.positive_despite_calibration_error
#print axioms BounceMixtures.cubic_residual
#print axioms BounceMixtures.sextic_sixth_gap
#print axioms BounceMixtures.sixth_gap_bound
#print axioms BounceMixtures.fixed_first
#print axioms BounceMixtures.second_branches
#print axioms BounceMixtures.avg_add
#print axioms BounceMixtures.avg_sub
#print axioms BounceMixtures.avg_mul_const
#print axioms BounceMixtures.curvature_cubic_bound
#print axioms BounceMixtures.relational_slice_shift
#print axioms BounceMixtures.lapse_average
#print axioms BounceMixtures.averaged_branch_polynomial
#print axioms BounceMixtures.rival_jets
#print axioms BounceMixtures.rival_curvatures
#print axioms BounceMixtures.regular_rival
#print axioms BounceMixtures.occupancy_scaling
#print axioms BounceMixtures.fourth_clock_units
#print axioms BounceMixtures.averaged_clock_density
#print axioms BounceMixtures.decic_family
#print axioms BounceMixtures.decic_same_jets
#print axioms BounceMixtures.decic_strict_separation
#print axioms BounceMixtures.doubled_volume_identifies
#print axioms BounceMixtures.fitted_fourth_equation
#print axioms BounceMixtures.expanding_decic_interval
