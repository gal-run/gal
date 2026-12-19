import Mathlib

open Filter Set
open scoped Topology

/-! Proper time has units H0⁻¹ and the canonical field uses the reduced Planck mass.
All algebra assumes a spatially flat background, scalar and conserved pressureless dust. -/
noncomputable section
namespace TransientResponse

/-- The differentiated background Klein–Gordon equation removes V'' from
the perturbation equation for the displacement X=f T, f=φ̇, g=ḟ/f. -/
theorem clock_factorization (f g H hd mass K2 T Z acc : ℝ) :
    f*acc+2*f*g*Z+(-3*H*f*g-(mass+3*hd)*f)*T+
      3*H*(f*Z+f*g*T)+(K2+mass)*f*T =
    f*(acc+(3*H+2*g)*Z+(K2-3*hd)*T) := by ring

theorem clock_inverse {f : ℝ} (hf : f≠0) (a b : ℝ) : f*a=f*b ↔ a=b := by
  exact mul_right_inj' hf

theorem scalar_stresses (f g H T Z : ℝ) :
    f*(f*Z+f*g*T)+(-f*(3*H+g))*(f*T)=f^2*(Z-3*H*T) ∧
    f*(f*Z+f*g*T)-(-f*(3*H+g))*(f*T)=f^2*(Z+(3*H+2*g)*T) := by
  constructor <;> ring

theorem regular_dust_and_clock (H rho f g D J T Z K2 : ℝ) :
    (-(2*H)*(J+(3/2)*f^2*T)+rho*D/2+2*f*(f*Z+f*g*T)-
      (-f*(3*H+g))*(f*T))-3*f^2*g*T-(3/2)*f^2*Z =
      -2*H*J+(rho*D+f^2*Z)/2 ∧
    J+(3/2)*f^2*T-(K2-3*(-(rho+f^2)/2))*T =
      J-(K2+(3/2)*rho)*T := by constructor <;> ring

theorem comoving_constraint (rho f fd grad H X Y T Phi D : ℝ)
    (kg : fd = -3*H*f-grad) :
    rho*(D-3*H*T)+f*(Y+fd*T+f*Phi)-f^2*Phi+grad*(X+f*T)+
      3*H*(rho*T+f*(X+f*T)) = rho*D+f*Y+(grad+3*H*f)*X := by
  rw [kg]; ring

theorem dust_velocity (rho f T X K2 : ℝ) :
    -K2*T+(3/2)*(rho*T+f*(X+f*T))+3*(-(rho+f^2)/2)*T =
      -K2*T+(3/2)*f*X := by ring

theorem damping_formula (H A C : ℝ) :
    3*H+2*H*(A/C-1/2)=2*H*(1+A/C) := by ring

theorem damping_positive {H A C : ℝ} (hH : 0<H) (hA : 0<A) (hC : 0<C) :
    0<2*H*(1+A/C) := by positivity

theorem restoring_floor {A : ℝ} (hA : 1≤A) (k : ℝ) :
    1≤k^2*A^2+(3/2)*((9/10)*A^3) := by
  have h3 : (1:ℝ)≤A^3 := by simpa using pow_le_pow_left₀ (by norm_num : (0:ℝ)≤1) hA 3
  nlinarith [mul_nonneg (sq_nonneg k) (sq_nonneg A)]

theorem frequency_decreases {H K2 rho : ℝ} (hH : 0≤H) (hk : 0≤K2) (hr : 0≤rho) :
    -2*H*K2-(9/2)*H*rho≤0 := by nlinarith [mul_nonneg hH hk,mul_nonneg hH hr]

theorem kinetic_envelope {d z : ℝ} (hd : 0<d) (hw : d≤1) (hz : 0≤z) :
    0≤(1+z)*(d/(d+z))^2 ∧ (1+z)*(d/(d+z))^2≤1 := by
  constructor
  · positivity
  · have hc : 0<d+z := by linarith
    rw [div_pow,← mul_div_assoc]
    apply (div_le_iff₀ (sq_pos_of_pos hc)).2
    have h : d*d≤d := by nlinarith [mul_nonneg hd.le (sub_nonneg.mpr hw)]
    nlinarith [mul_nonneg (sub_nonneg.mpr h) hz, mul_nonneg hd.le hz, sq_nonneg z]

def en (D J T Z w : ℝ) := (D^2+J^2+Z^2+w*T^2)/2

theorem energy_identity (D J T Z H rho f2 gamma w wd : ℝ) :
    D*(J+(3/2)*f2*T)+J*(-2*H*J+(rho*D+f2*Z)/2)+
      Z*(J-w*T-gamma*Z)+w*T*Z+wd*T^2/2 =
    (1+rho/2)*D*J+(3/2)*f2*D*T+(1+f2/2)*J*Z-
      2*H*J^2-gamma*Z^2+wd*T^2/2 := by ring

theorem unforced_clock_energy {gamma wd : ℝ} (hg : 0≤gamma) (hw : wd≤0)
    (T Z w : ℝ) :
    Z*(-w*T-gamma*Z)+w*T*Z+wd*T^2/2 ≤ 0 := by
  nlinarith [mul_nonneg hg (sq_nonneg Z), mul_nonpos_of_nonpos_of_nonneg hw (sq_nonneg T)]

theorem energy_cross_bounds (D J T Z w : ℝ) (hw : 1≤w) :
    0≤en D J T Z w ∧ D*J≤en D J T Z w ∧ D*T≤en D J T Z w ∧ J*Z≤en D J T Z w := by
  unfold en
  have h := mul_nonneg (sub_nonneg.mpr hw) (sq_nonneg T)
  refine ⟨?_,?_,?_,?_⟩ <;>
    nlinarith [h,sq_nonneg D,sq_nonneg J,sq_nonneg Z,sq_nonneg T,
      sq_nonneg (D-J),sq_nonneg (D-T),sq_nonneg (J-Z)]

theorem uniform_energy_rate {H rho f2 gamma w wd R F : ℝ}
    (hH : 0≤H) (hr : 0≤rho) (hf : 0≤f2) (hg : 0≤gamma)
    (hw : 1≤w) (hd : wd≤0) (hR : rho≤R) (hF : f2≤F) (D J T Z : ℝ) :
    (1+rho/2)*D*J+(3/2)*f2*D*T+(1+f2/2)*J*Z-
      2*H*J^2-gamma*Z^2+wd*T^2/2 ≤ (2+R/2+2*F)*en D J T Z w := by
  obtain ⟨he,h1,h2,h3⟩ := energy_cross_bounds D J T Z w hw
  have a := mul_le_mul_of_nonneg_left h1 (by positivity : 0≤1+rho/2)
  have b := mul_le_mul_of_nonneg_left h2 (by positivity : 0≤(3/2)*f2)
  have c := mul_le_mul_of_nonneg_left h3 (by positivity : 0≤1+f2/2)
  nlinarith [a,b,c,mul_nonneg hH (sq_nonneg J),mul_nonneg hg (sq_nonneg Z),
    mul_nonpos_of_nonpos_of_nonneg hd (sq_nonneg T),
    mul_nonneg (sub_nonneg.mpr hR) he,mul_nonneg (sub_nonneg.mpr hF) he]

/-- First variation of the dust expansion scalar gives the local Raychaudhuri diagnostic. -/
theorem local_acceleration_stress {H : ℝ} (hH : H≠0) (rho D f2 g T Z q P : ℝ) :
    (rho*D+f2*(Z-3*H*T)+3*f2*(Z+(3*H+2*g)*T))/(6*H^2)+2*q*P/(3*H)=
    rho*D/(6*H^2)+2*q*P/(3*H)+(2/3)*f2*Z/H^2+f2*(H+g)*T/H^2 := by
  field_simp
  ring

theorem pressure_pole {d : ℝ} (hd : d≠0) (C B T : ℝ) :
    d*(C+B*(1/2+1/d)*T)=B*T+d*(C+B*T/2) := by
  field_simp
  ring

theorem scale_unfixed {l H : ℝ} (hl : l≠0) (hh : H≠0) (rho pressure : ℝ) :
    (l^2*rho+3*l^2*pressure)/(6*(l*H)^2)=(rho+3*pressure)/(6*H^2) := by
  field_simp

theorem exact_layer_mass {d s A : ℝ} (hd : d≠0) (hs : s≠0) (hA : A≠0) (h : ℝ) :
    let r := A/(d*s);
    -(d^2/A^2)*((h+r-1/2)*(5/2+r)+r*(r-1))=
      -2/s^2-d*(1+h)/(A*s)-d^2*((5/2)*h-5/4)/A^2 := by
  dsimp
  field_simp
  ring

def scale (d s : ℝ) := 1+d*(s-1)
def squareRate (d s : ℝ) := (3/10)*(scale d s)^3+7/10+(13/10)*d*(s-1)/s
def logRate (d s : ℝ) := -((9/10)*(scale d s)^3+(13/10)*(scale d s)/s^2)/(2*squareRate d s)
def regMass (d s : ℝ) := -2/s^2-d*(1+logRate d s)/(scale d s*s)-
    d^2*((5/2)*logRate d s-5/4)/(scale d s)^2

theorem layer_limit {s : ℝ} (hs : s≠0) (kap : ℝ) :
    Tendsto (fun d => kap^2/squareRate d s+regMass d s) (𝓝 0) (𝓝 (kap^2-2/s^2)) := by
  have c : ContinuousAt (fun d => kap^2/squareRate d s+regMass d s) 0 := by
    unfold regMass logRate squareRate scale
    fun_prop (disch := norm_num [hs])
  convert c.tendsto using 1
  norm_num [regMass,logRate,squareRate,scale,hs]
  ring

theorem friction_limit {s : ℝ} (hs : s≠0) :
    Tendsto (fun d => -d*(logRate d s+2)/scale d s) (𝓝 0) (𝓝 0) := by
  have c : ContinuousAt (fun d => -d*(logRate d s+2)/scale d s) 0 := by
    unfold logRate squareRate scale
    fun_prop (disch := norm_num [hs])
  simpa [scale] using c.tendsto

theorem oscillator_intertwiner {s : ℝ} (hs : s≠0) (kap p v : ℝ) :
    (-kap^2*v-(-kap^2*p)/s+2*v/s^2-2*p/s^3)+
      (kap^2-2/s^2)*(v-p/s) = 0 := by field_simp; ring

theorem oscillator_wronskian {s : ℝ} (hs : s≠0) (kap p v a b : ℝ) :
    (v-p/s)*(-kap^2*a-b/s+a/s^2)-(b-a/s)*(-kap^2*p-v/s+p/s^2)=kap^2*(p*b-v*a) := by
  field_simp
  ring

def layerSol (a b s : ℝ) := a*s^2+b/s
def layerSlope (a b s : ℝ) := 2*a*s-b/s^2
def layerAccel (a b s : ℝ) := 2*a+2*b/s^3

theorem layer_first_derivative {s : ℝ} (hs : s≠0) (a b : ℝ) :
    HasDerivAt (layerSol a b) (layerSlope a b s) s := by
  have h := (((hasDerivAt_id s).pow 2).const_mul a).add ((hasDerivAt_const s b).div (hasDerivAt_id s) hs)
  apply h.congr_deriv
  simp [layerSlope]
  ring

theorem layer_second_derivative {s : ℝ} (hs : s≠0) (a b : ℝ) :
    HasDerivAt (layerSlope a b) (layerAccel a b s) s := by
  have h := ((hasDerivAt_id s).const_mul (2*a)).sub
    ((hasDerivAt_const s b).div ((hasDerivAt_id s).pow 2) (pow_ne_zero 2 hs))
  apply h.congr_deriv
  simp [layerAccel]
  field_simp
  ring

theorem zero_wavenumber_ode {s : ℝ} (hs : s≠0) (a b : ℝ) :
    layerAccel a b s-(2/s^2)*layerSol a b s=0 := by
  unfold layerAccel layerSol
  field_simp
  ring

theorem position_seed {L : ℝ} (hL : L≠0) :
    layerSol (1/(3*L^2)) (2*L/3) L=1 ∧ layerSlope (1/(3*L^2)) (2*L/3) L=0 := by
  unfold layerSol layerSlope
  constructor <;> field_simp <;> ring

theorem local_seed_response {L : ℝ} (hL : L≠0) :
    (2*layerSlope (1/(3*L^2)) (2*L/3) 1-layerSol (1/(3*L^2)) (2*L/3) 1)/3=
      1/(3*L^2)-2*L/3 := by
  unfold layerSol layerSlope
  field_simp
  ring

/-- The differential energy estimate on a fixed dust-time interval implies a
finite-growth bound with the same width-independent constant C. -/
theorem energy_on_interval {a b C : ℝ} (hab : a≤b) (E D : ℝ → ℝ)
    (hE : ∀ t ∈ Set.Icc a b, HasDerivAt E (D t) t)
    (hD : ∀ t ∈ Set.Icc a b, D t≤C*E t) :
    E b≤E a*Real.exp (C*(b-a)) := by
  let F := fun t => E t*Real.exp (C*(b-t))
  have derivF (t : ℝ) (ht : t∈Set.Icc a b) :
      HasDerivAt F ((D t-C*E t)*Real.exp (C*(b-t))) t := by
    have h := (hE t ht).mul (((((hasDerivAt_const t b).sub (hasDerivAt_id t)).const_mul C)).exp)
    apply h.congr_deriv
    simp
    ring
  have anti : AntitoneOn F (Set.Icc a b) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc a b)
    · exact fun t ht => (derivF t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (derivF t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      rw [(derivF t (interior_subset ht)).deriv]
      exact mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr (hD t (interior_subset ht))) (Real.exp_pos _).le
  have out := anti (Set.left_mem_Icc.mpr hab) (Set.right_mem_Icc.mpr hab) hab
  simpa [F] using out

theorem clock_pressure_limit (B T0 C0 : ℝ) (T C : ℝ → ℝ)
    (hT : Tendsto T (𝓝 0) (𝓝 T0)) (hC : Tendsto C (𝓝 0) (𝓝 C0)) :
    Tendsto (fun d => B*T d+d*(C d+B*T d/2)) (𝓝 0) (𝓝 (B*T0)) := by
  have hB := tendsto_const_nhds (x := B) (f := 𝓝 (0:ℝ))
  have e := (hB.mul hT).add (tendsto_id.mul (hC.add ((hB.mul hT).div_const 2)))
  simpa using e

theorem clock_poisson (rho f ft H g D T Z : ℝ) (kg : ft=f*g) :
    rho*D+f*(f*Z+ft*T)+(-f*(3*H+g)+3*H*f)*(f*T)=rho*D+f^2*Z := by
  rw [kg]; ring

theorem microwave_cross_bound {cross a b : ℝ} (h : |cross|≤a*b) :
    |2*cross+b^2|≤2*a*b+b^2 := by
  have t := abs_add_le (2*cross) (b^2)
  rw [abs_mul,abs_of_nonneg (by norm_num : (0:ℝ)≤2),abs_of_nonneg (sq_nonneg b)] at t
  linarith

/-- Lipschitz control uniform in the width passes convergence from interior
redshifts to the observer, even though the rate equation is singular there. -/
theorem observer_clock_limit (u : ℕ → ℝ → ℝ) (v : ℝ → ℝ) {L : ℝ} (hl : 0≤L)
    (hu : ∀ n x, 0<x → x≤1 → |u n 0-u n x|≤L*x)
    (hv : ∀ x, 0<x → x≤1 → |v x-v 0|≤L*x)
    (inter : ∀ x, 0<x → x≤1 → ∀ e>0, ∃ N : ℕ, ∀ n≥N, |u n x-v x|<e) :
    ∀ e>0, ∃ N : ℕ, ∀ n≥N, |u n 0-v 0|<e := by
  intro e he
  have hden : 0<4*(L+1) := by linarith
  let x := min 1 (e/(4*(L+1)))
  have hx : 0<x := lt_min (by norm_num) (div_pos he hden)
  have hx1 : x≤1 := min_le_left _ _
  have hx2 : x*(4*(L+1))≤e := (le_div_iff₀ hden).mp (min_le_right _ _)
  obtain ⟨N,hN⟩ := inter x hx hx1 (e/2) (by linarith)
  refine ⟨N,fun n hn => ?_⟩
  have a := abs_sub_le (u n 0) (u n x) (v 0)
  have b := abs_sub_le (u n x) (v x) (v 0)
  nlinarith [a,b,hu n x hx hx1,hv x hx hx1,hN n hn]

end TransientResponse

#print axioms TransientResponse.clock_factorization
#print axioms TransientResponse.clock_inverse
#print axioms TransientResponse.scalar_stresses
#print axioms TransientResponse.regular_dust_and_clock
#print axioms TransientResponse.comoving_constraint
#print axioms TransientResponse.dust_velocity
#print axioms TransientResponse.damping_formula
#print axioms TransientResponse.damping_positive
#print axioms TransientResponse.restoring_floor
#print axioms TransientResponse.frequency_decreases
#print axioms TransientResponse.kinetic_envelope
#print axioms TransientResponse.energy_identity
#print axioms TransientResponse.unforced_clock_energy
#print axioms TransientResponse.energy_cross_bounds
#print axioms TransientResponse.uniform_energy_rate
#print axioms TransientResponse.local_acceleration_stress
#print axioms TransientResponse.pressure_pole
#print axioms TransientResponse.scale_unfixed
#print axioms TransientResponse.exact_layer_mass
#print axioms TransientResponse.layer_limit
#print axioms TransientResponse.friction_limit
#print axioms TransientResponse.oscillator_intertwiner
#print axioms TransientResponse.oscillator_wronskian
#print axioms TransientResponse.layer_first_derivative
#print axioms TransientResponse.layer_second_derivative
#print axioms TransientResponse.zero_wavenumber_ode
#print axioms TransientResponse.position_seed
#print axioms TransientResponse.local_seed_response
#print axioms TransientResponse.energy_on_interval
#print axioms TransientResponse.clock_pressure_limit
#print axioms TransientResponse.clock_poisson
#print axioms TransientResponse.microwave_cross_bound
#print axioms TransientResponse.observer_clock_limit
