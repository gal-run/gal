import Mathlib

/-! Negative-vacuum de Sitter branch of the three-mode horizon action.
The scalar gradient changes sign near any focus. The estimates below control
the full nonlinear vector field in a nonempty neighbourhood of equilibrium. -/
namespace VacuumFocus
noncomputable section

theorem response_implies_focus (c σ : ℝ) (hc : 6<c)
    (h : (1-c/6)*σ=1) (small : |σ|≤1) : 75/8<c := by
  have hs := (abs_le.mp small).1
  have hk : 0≤c/6-1 := by linarith
  nlinarith [mul_nonneg hk (show 0≤σ+1 by linarith)]

theorem unsuppressed_without_focus (c σ : ℝ) (hc : 6<c) (band : c≤75/8)
    (h : (1-c/6)*σ=1) : 16/9≤-σ := by
  have hneg : σ<0 := by
    by_contra! he
    nlinarith [mul_nonneg (show 0≤c/6-1 by linarith) he]
  nlinarith [mul_nonneg (show 0≤75/8-c by linarith) (neg_nonneg.mpr hneg.le)]

theorem exact_force (k x y y' : ℝ) (acc : y'+3*y+k*(1+x)=k*(1+x)^3) :
    y'= -3*y+2*k*x+k*x^2*(3+x) := by linear_combination acc

theorem rotating_coordinates (x v dx dv ω k : ℝ) (freq : ω^2= -2*k-9/4)
    (hx : dx = -3*x/2+ω*v) (hw : ω*dv= -3*dx+2*k*x+k*x^2*(3+x)+3*dx/2) :
    ω*dv= -ω^2*x-3*ω*v/2+k*x^2*(3+x) := by
  linear_combination hw - (3/2)*hx + x*freq

theorem force_bound (x r k ω : ℝ) (hw : 0<ω) (hx : |x|≤r) (hr : r≤1) :
    |k*x^2*(3+x)/ω| ≤ (4*|k| *r/ω)*r := by
  have rpos := (abs_nonneg x).trans hx
  have hx1 := abs_le.mp (hx.trans hr)
  have h3 : |3+x|≤4 := abs_le.mpr ⟨by linarith [hx1.1],by linarith [hx1.2]⟩
  have hsq : |x|^2≤r^2 := by nlinarith [mul_nonneg (show 0≤r-|x| by linarith) (show 0≤r+|x| by positivity)]
  rw [abs_div,abs_of_pos hw,abs_mul,abs_mul,abs_pow]
  rw [div_mul_eq_mul_div]
  apply div_le_div_of_nonneg_right _ hw.le
  calc
    |k| *|x|^2*|3+x| ≤ |k| *r^2*4 :=
      mul_le_mul (mul_le_mul_of_nonneg_left hsq (abs_nonneg _)) h3 (abs_nonneg _) (by positivity)
    _ = _ := by ring

theorem angular_control (x v dx dv N ω r : ℝ) (hr : 0<r)
    (circle : x^2+v^2=r^2) (hx : |x|≤r) (small : |N|≤ω/2*r)
    (vx : dx= -3*x/2+ω*v) (vv : dv= -ω*x-3*v/2+N) :
    x*dv-v*dx ≤ -(ω/2)*r^2 := by
  have h := mul_le_mul hx small (abs_nonneg _) hr.le
  have h1 : x*N ≤ ω/2*r^2 := by
    calc
      x*N ≤ |x*N| := le_abs_self _
      _ = |x| *|N| := abs_mul _ _
      _ ≤ _ := by nlinarith only [h]
  rw [vx,vv]
  nlinarith only [h1, congrArg (fun a : ℝ => ω*a) circle]

theorem radial_control (x v dx dv N ω r : ℝ) (hr : 0<r)
    (circle : x^2+v^2=r^2) (hv : |v|≤r) (small : |N|≤3/4*r)
    (vx : dx= -3*x/2+ω*v) (vv : dv= -ω*x-3*v/2+N) :
    -(9/4)*r^2 ≤ x*dx+v*dv ∧ x*dx+v*dv ≤ -(3/4)*r^2 := by
  have h := mul_le_mul hv small (abs_nonneg _) hr.le
  have habs : |v*N|≤3/4*r^2 := by rw [abs_mul]; nlinarith only [h]
  have hs := abs_le.mp habs
  rw [vx,vv];constructor <;> nlinarith only [circle,hs.1,hs.2]

theorem crossing_sound (y y' Hs g : ℝ) (acc : y'= -3*y)
    (kin : Hs=y'-y-2*y^2) (sound : g= -2*Hs) : g=4*y*(2+y) := by
  rw [sound,kin,acc];ring

theorem sound_sign_switch (y₁ y₂ : ℝ) (hp : 0<y₁) (hn : y₂<0) (hs : -1<y₂) :
    0<4*y₁*(2+y₁) ∧ 4*y₂*(2+y₂)<0 := by
  constructor
  · positivity
  · exact mul_neg_of_neg_of_pos (by linarith) (by linarith)

end
end VacuumFocus

#print axioms VacuumFocus.response_implies_focus
#print axioms VacuumFocus.unsuppressed_without_focus
#print axioms VacuumFocus.exact_force
#print axioms VacuumFocus.rotating_coordinates
#print axioms VacuumFocus.force_bound
#print axioms VacuumFocus.angular_control
#print axioms VacuumFocus.radial_control
#print axioms VacuumFocus.crossing_sound
#print axioms VacuumFocus.sound_sign_switch
