import Mathlib

/-! Homogeneous and quadratic consequences of the rescaled Li–Miao/Lin action.
Densities have units of H², and b is an independent constant vacuum density
in the same units. The matter coupling and Planck mass are fixed. -/
namespace CovariantHorizon
noncomputable section

theorem trace_eliminates_multiplier (E Hdot m r b X Y : ℝ)
    (h : E = m+r+b+X+Y) (v : Hdot = -3*m/2-2*r-X-2*Y) :
    2*E+Hdot = 2*b+m/2+X := by linarith

theorem signed_energy_exchange (H R X Y Xdot Ydot : ℝ)
    (hx : Xdot = -2*H*X+2*X/R) (hy : Ydot = -4*H*Y-2*X/R) :
    Xdot+Ydot = -2*H*(X+2*Y) := by rw [hx,hy];ring

theorem homogeneous_fixed_point (c b H2 X Y : ℝ)
    (h : H2=b+X+Y) (v : X+2*Y=0) (r : 3*X=c*H2) :
    (1-c/6)*H2=b := by linarith

theorem critical_shift_excluded (b H2 : ℝ) (hb : b ≠ 0) :
    ¬ ((1-(6:ℝ)/6)*H2=b) := by simp [hb.symm]

theorem finite_shift (c b₁ b₂ E₁ E₂ : ℝ) (h₁ : (1-c/6)*E₁=b₁)
    (h₂ : (1-c/6)*E₂=b₂) : b₂-b₁=(1-c/6)*(E₂-E₁) := by
  rw [← h₁,← h₂];ring

theorem positive_shift_amplified (c k δb δE : ℝ) (hc : 0 < c) (h6 : c < 6)
    (hk : k=1-c/6) (hb : 0<δb) (h : δb=k*δE) : δb<δE := by
  have kpos : 0<k := by linarith
  have ksmall : 0<1-k := by linarith
  have ep : 0<δE := by by_contra! he; nlinarith [mul_nonpos_of_nonneg_of_nonpos kpos.le he]
  nlinarith [mul_pos ksmall ep]

theorem duffing_rescaling (R Rs Rss κ b f : ℝ)
    (h : Rss+3*Rs+2*R=2*b*R^3+κ*R+f) :
    Rss+3*Rs+(2-κ)*R=2*b*R^3+f := by linarith

theorem energy_balance (R v acc k b source : ℝ)
    (h : acc+3*v+k*R=2*b*R^3+source) :
    v*acc+k*R*v-2*b*R^3*v = -3*v^2+source*v := by
  linear_combination v*h

theorem exact_LCDM_trace (m r Λ b X : ℝ)
    (trc : 2*(m+r+Λ)+(-3*m/2-2*r)=2*b+m/2+X) : X=2*(Λ-b) := by linarith

theorem constant_radius_forces_constant_H (R H₁ H₂ : ℝ)
    (h₁ : H₁*R=1) (h₂ : H₂*R=1) : H₁=H₂ := by
  have hr : R≠0 := by intro h;rw [h] at h₁;norm_num at h₁
  exact mul_right_cancel₀ hr (h₁.trans h₂.symm)

theorem enthalpy_current (a H R X Y Xdot Ydot : ℝ)
    (hx : Xdot = -2*H*X+2*X/R) (hy : Ydot = -4*H*Y-2*X/R) :
    4*H*a^4*(X+2*Y)+a^4*(Xdot+2*Ydot) = 2*a^4*X*(H-1/R) := by
  rw [hx,hy];ring

theorem stable_sound_window (X Y β : ℝ) (hX : 0<X) (hJ : 0<X+2*Y)
    (hY : Y≤0) (hβ : 4≤β) : 0<4*(X+2*Y)/(β*X) ∧ 4*(X+2*Y)/(β*X)≤1 := by
  have hden : 0<β*X := mul_pos (by linarith) hX
  constructor
  · exact div_pos (by linarith) hden
  · apply (div_le_iff₀ hden).2
    nlinarith [mul_nonneg (sub_nonneg.mpr hβ) hX.le]

theorem critical_masses (β : ℝ) (lo : 4≤β) (hi : β<6) :
    0<(6/β-1) ∧ 0<24-β := by
  have hβ : 0<β := by linarith
  constructor
  · have : (1:ℝ)<6/β := (lt_div_iff₀ hβ).2 (by linarith)
    linarith
  · linarith

end
end CovariantHorizon

#print axioms CovariantHorizon.trace_eliminates_multiplier
#print axioms CovariantHorizon.signed_energy_exchange
#print axioms CovariantHorizon.homogeneous_fixed_point
#print axioms CovariantHorizon.critical_shift_excluded
#print axioms CovariantHorizon.finite_shift
#print axioms CovariantHorizon.positive_shift_amplified
#print axioms CovariantHorizon.duffing_rescaling
#print axioms CovariantHorizon.energy_balance
#print axioms CovariantHorizon.exact_LCDM_trace
#print axioms CovariantHorizon.constant_radius_forces_constant_H
#print axioms CovariantHorizon.enthalpy_current
#print axioms CovariantHorizon.stable_sound_window
#print axioms CovariantHorizon.critical_masses
