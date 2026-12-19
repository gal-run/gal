import Mathlib
noncomputable section
open Finset
namespace TransferCone

def quad (a b c x y : ℝ) := a*x^2+2*b*x*y+c*y^2
def cov (a b c x y z t : ℝ) := a*x*z+b*(x*t+y*z)+c*y*t
def psd (a b c : ℝ) := 0≤a ∧ 0≤c ∧ b^2≤a*c

theorem zero_diagonal (b c : ℝ) (h : psd 0 b c) : b=0 := by
  have hh:=h.2.2
  nlinarith [sq_nonneg b]

theorem square_completion (a b c x y : ℝ) :
    a*quad a b c x y=(a*x+b*y)^2+(a*c-b^2)*y^2 := by unfold quad;ring

theorem quadratic_positive (a b c x y : ℝ) (h : psd a b c) : 0≤quad a b c x y := by
  by_cases z : a=0
  · subst a;have hb:=zero_diagonal b c h;subst b;simp [quad];exact mul_nonneg h.2.1 (sq_nonneg y)
  · have ha:=lt_of_le_of_ne h.1 (Ne.symm z)
    apply nonneg_of_mul_nonneg_right (a:=a)
    · rw [square_completion];exact add_nonneg (sq_nonneg _) (mul_nonneg (sub_nonneg.mpr h.2.2) (sq_nonneg y))
    · exact ha

theorem gram_determinant (a b c x y z t : ℝ) :
    quad a b c x y*quad a b c z t-(cov a b c x y z t)^2=(a*c-b^2)*(x*t-y*z)^2 := by
  unfold quad cov;ring

theorem transformed_psd (a b c x y z t : ℝ) (h : psd a b c) :
    psd (quad a b c x y) (cov a b c x y z t) (quad a b c z t) := by
  refine ⟨quadratic_positive _ _ _ _ _ h,quadratic_positive _ _ _ _ _ h,?_⟩
  apply sub_nonneg.mp;rw [gram_determinant];exact mul_nonneg (sub_nonneg.mpr h.2.2) (sq_nonneg _)

theorem scale_psd (a b c scale : ℝ) (h : psd a b c) (hl : (0 : ℝ) ≤ scale) : psd (scale*a) (scale*b) (scale*c) := by
  refine ⟨mul_nonneg hl h.1,mul_nonneg hl h.2.1,?_⟩
  have hh:=mul_nonneg (sq_nonneg scale) (sub_nonneg.mpr h.2.2)
  nlinarith only [hh]

theorem inverse_two_channel (a b c x y z t : ℝ) (d : x*t-y*z≠0) :
    ∃ A B C : ℝ, (psd a b c → psd A B C) ∧
      quad A B C x y=a ∧ cov A B C x y z t=b ∧ quad A B C z t=c := by
  let f:=1/(x*t-y*z)^2
  refine ⟨f*quad a b c t (-y), f*cov a b c t (-y) (-z) x, f*quad a b c (-z) x,?_,?_,?_,?_⟩
  · intro h;exact scale_psd _ _ _ f (transformed_psd _ _ _ _ _ _ _ h) (div_nonneg zero_le_one (sq_nonneg _))
  all_goals unfold quad cov;dsimp [f];field_simp;ring

theorem null_covector (a b c d e f : ℝ) :
    (c*f-d*e)*a+(e*b-f*a)*c+(a*d-b*c)*e=0 ∧
    (c*f-d*e)*b+(e*b-f*a)*d+(a*d-b*c)*f=0 := by constructor <;> ring

theorem null_power (a b c u v : ℝ) (hu : u=0) (hv : v=0) : quad a b c u v=0 := by
  simp [quad,hu,hv]

theorem positive_rival (g W : ℝ) (hg : g≠0) (hw : 0<W) : 0<W*g^2 :=
  mul_pos hw (sq_pos_of_ne_zero hg)

theorem window_rank_generation (w v a b c d : ℝ) :
    (w*a^2+v*c^2)*(w*b^2+v*d^2)-(w*a*b+v*c*d)^2=w*v*(a*d-b*c)^2 := by ring

theorem mixed_window_full_rank (w v a b c d : ℝ) (hw : 0<w) (hv : 0<v) (hd : a*d-b*c≠0) :
    0<(w*a^2+v*c^2)*(w*b^2+v*d^2)-(w*a*b+v*c*d)^2 := by
  rw [window_rank_generation];positivity

theorem coherent_sum (ι : Type*) (I : Finset ι) (p : ι→ℝ) (hp : ∀ i∈I, 0≤p i) :
    (∑ i∈I, p i)=0 ↔ ∀ i∈I, p i=0 := by
  exact Finset.sum_eq_zero_iff_of_nonneg hp

theorem dual_pairing (a b c p q r : ℝ) (h : psd a b c) (g : psd p q r) :
    0≤a*p+2*b*q+c*r := by
  by_cases z : a=0
  · subst a;have hb:=zero_diagonal b c h;subst b;simp;exact mul_nonneg h.2.1 g.2.1
  by_cases z1 : p=0
  · subst p;have hq:=zero_diagonal q r g;subst q;simp;exact mul_nonneg h.2.1 g.2.1
  have hap:=mul_pos (lt_of_le_of_ne h.1 (Ne.symm z)) (lt_of_le_of_ne g.1 (Ne.symm z1))
  have hh : b^2*q^2≤(a*c)*(p*r):=mul_le_mul h.2.2 g.2.2 (sq_nonneg _) (mul_nonneg h.1 h.2.1)
  have hp : 0≤a*p*(a*p+2*b*q+c*r):=by nlinarith only [hh,sq_nonneg (a*p+b*q)]
  exact nonneg_of_mul_nonneg_right hp hap

theorem cone_functional (ι : Type*) (I : Finset ι) (a b c p q r : ι→ℝ)
    (h : ∀ i∈I, psd (a i) (b i) (c i)) (g : ∀ i∈I, psd (p i) (q i) (r i)) :
    0≤∑ i∈I,(a i*p i+2*b i*q i+c i*r i) := by
  apply Finset.sum_nonneg;intro i hi;exact dual_pairing _ _ _ _ _ _ (h i hi) (g i hi)

theorem calibrated_support (a b g x v : ℝ) (hg : 0<g) (hv : x^2≤v) :
    a+2*b*x-g*v≤a+b^2/g := by
  have h : 0≤g^2*(v-x^2):=mul_nonneg (sq_nonneg _) (sub_nonneg.mpr hv)
  have h2 : 2*b*x-g*v≤b^2/g:=by
    apply (le_div_iff₀ hg).2
    nlinarith only [h,sq_nonneg (g*x-b)]
  linarith

theorem calibrated_identity (a b g x v : ℝ) :
    g*(a+2*b*x-g*v)=(g*a+b^2)-(g*x-b)^2-g^2*(v-x^2) := by ring

theorem covariance_unit (p q r scale : ℝ) :
    (scale*q)^2≤p*(scale^2*r) ↔ scale^2*(p*r-q^2)≥0 := by constructor <;> intro h <;> nlinarith only [h]

theorem anomaly_equation (M A X V : ℝ) (trace : M*X=V+A*X^2) :
    (M-2*A*X)^2=M^2-4*A*V := by linear_combination -4*A*trace

theorem zero_vacuum_branches (M A X : ℝ) (ha : A≠0) (trace : M*X=A*X^2) :
    X=0 ∨ X=M/A := by
  have h : X*(A*X-M)=0:=by nlinarith only [trace]
  rcases mul_eq_zero.mp h with h|h
  · exact Or.inl h
  · right;apply (eq_div_iff ha).2;linarith only [h,mul_comm X A]

theorem unchanged_couplings_distinguish_shift (M A X V D : ℝ)
    (first : M*X=V+A*X^2) (second : M*X=V+D+A*X^2) : D=0 := by linarith

theorem anomaly_response (M A X E : ℝ) (d : M*E=1+2*A*X*E) : (M-2*A*X)*E=1 := by
  linear_combination d

theorem curvature_squared_cancels (R g : ℝ) : 2*R*(R*g/4)-R^2*g/2=0 := by ring

theorem unit_loop_ratio (M A X : ℝ) (hm : M≠0) (hx : X≠0) (trace : M*X=A*X^2) :
    A*X/M=1 := by
  apply (div_eq_one_iff_eq hm).2;apply mul_right_cancel₀ hx;linear_combination -trace

end TransferCone

#print axioms TransferCone.zero_diagonal
#print axioms TransferCone.square_completion
#print axioms TransferCone.quadratic_positive
#print axioms TransferCone.gram_determinant
#print axioms TransferCone.transformed_psd
#print axioms TransferCone.scale_psd
#print axioms TransferCone.inverse_two_channel
#print axioms TransferCone.null_covector
#print axioms TransferCone.null_power
#print axioms TransferCone.positive_rival
#print axioms TransferCone.window_rank_generation
#print axioms TransferCone.mixed_window_full_rank
#print axioms TransferCone.coherent_sum
#print axioms TransferCone.dual_pairing
#print axioms TransferCone.cone_functional
#print axioms TransferCone.calibrated_support
#print axioms TransferCone.calibrated_identity
#print axioms TransferCone.covariance_unit
#print axioms TransferCone.anomaly_equation
#print axioms TransferCone.zero_vacuum_branches
#print axioms TransferCone.unchanged_couplings_distinguish_shift
#print axioms TransferCone.anomaly_response
#print axioms TransferCone.curvature_squared_cancels
#print axioms TransferCone.unit_loop_ratio
