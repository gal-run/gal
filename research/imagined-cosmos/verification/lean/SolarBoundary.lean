import Mathlib

noncomputable section
open Real Filter
open scoped Topology

namespace SolarBoundary

/-- Production suppression cancels the residence-time factor at a fixed energy. -/
theorem boost_cancellation (flux mix beta mass energy : ℝ) (hb : beta ≠ 0) :
    (flux * mix * beta) * (mass / (beta * energy)) = flux * mix * (mass/energy) := by
  by_cases he : energy = 0
  · simp [he]
  · field_simp

theorem decay_bound (flux mix width boost survival acceptance : ℝ)
    (hf : 0 ≤ flux*mix*width) (hb : 0 ≤ boost) (hb' : boost ≤ 1)
    (hs : 0 ≤ survival) (hs' : survival ≤ 1) (ha' : acceptance ≤ 1) :
    flux*mix*width*(boost*survival*acceptance) ≤ flux*mix*width := by
  have b : boost*survival ≤ 1 := (mul_le_mul_of_nonneg_left hs' hb).trans (by simpa using hb')
  have c : boost*survival*acceptance ≤ 1 := (mul_le_mul_of_nonneg_left ha' (mul_nonneg hb hs)).trans (by simpa using b)
  simpa using mul_le_mul_of_nonneg_left c hf

theorem majorana_angle_sum (even odd angle : ℝ) :
    (even+odd*angle)+(even-odd*angle)=2*even := by ring

theorem variance_two (p a b : ℝ) :
    p*a^2+(1-p)*b^2-(p*a+(1-p)*b)^2=p*(1-p)*(a-b)^2 := by ring

/-- Removing a single common phase preserves every normalized insertion with nonzero partition. -/
theorem fixed_volume_ratio (z obs phase : ℂ) (hz : z ≠ 0) (hp : phase ≠ 0) :
    (phase*obs)/(phase*z)=obs/z := by field_simp

theorem sector_derivative (a z v : ℂ → ℂ) (t u : ℂ)
    (ha : HasDerivAt a (-Complex.I*u*a t) t)
    (hz : HasDerivAt z (-Complex.I*v t*z t) t) (hn : z t ≠ 0) :
    HasDerivAt (fun x => a x/z x) (-Complex.I*(u-v t)*(a t/z t)) t := by
  convert ha.div hz hn using 1
  field_simp
  ring

theorem stationary_sector_iff (u mean amplitude : ℂ) (ha : amplitude ≠ 0) :
    -Complex.I*(u-mean)*amplitude=0 ↔ u=mean := by
  simp [mul_eq_zero,ha,sub_eq_zero]

/-- A complete set of normalized sector responses vanishes only on one volume sector.
The weights may be complex, as on a Lorentzian contour. -/
theorem unique_supported_volume {ι : Type*} (A : ι → ℂ) (volume : ι → ℂ) (mean : ℂ)
    (flat : ∀ i, -Complex.I*(volume i-mean)*A i=0) :
    ∀ i j, A i ≠ 0 → A j ≠ 0 → volume i=volume j := by
  intro i j hi hj
  exact ((stationary_sector_iff _ _ _ hi).mp (flat i)).trans
    ((stationary_sector_iff _ _ _ hj).mp (flat j)).symm

theorem physical_shift_vs_scheme (bare matter c : ℝ) :
    (bare-c)+(matter+c)=bare+matter ∧ bare+(matter+c)=(bare+matter)+c := by constructor <;> ring

theorem unrestricted_counterterm (matter target : ℝ) : ∃ bare : ℝ, bare+matter=target :=
  ⟨target-matter,by ring⟩

theorem lapse_volume_insertion (n q0 q1 lam : ℝ) :
    n*(q0+q1)/2-lam*n^3/18= -(lam*n^3/18-n*(q0+q1)/2) := by ring

theorem action_source_derivative (n q0 q1 lam : ℝ) :
    HasDerivAt (fun L : ℝ => L^2*n^3/36+n*(3-L*(q0+q1)/2)-3*(q1-q0)^2/(4*n))
      (-(n*(q0+q1)/2-lam*n^3/18)) lam := by
  have h1 := ((((hasDerivAt_id lam).pow 2).mul_const (n^3)).div_const 36)
  have h2 := ((((hasDerivAt_id lam).mul_const (q0+q1)).div_const 2).const_sub 3).const_mul n
  convert ((h1.add h2).sub_const (3*(q1-q0)^2/(4*n))) using 1
  · funext t; rfl
  · simp; ring

theorem causal_height (saddle intersection : ℝ) (flow : saddle ≤ intersection) (realCycle : intersection=0) :
    saddle ≤ 0 := by linarith

theorem relative_action_insufficient (B : ℝ) (pos : 0<B) :
    ∃ h₁ h₂ : ℝ, h₁-B<0 ∧ 0<h₂-B :=
  ⟨0,2*B,by constructor <;> linarith⟩

theorem inverse_wdw (h p q k L g g'' : ℝ)
    (hq : q ≠ 0) (hp : p ≠ 0) (hg : g ≠ 0) (eq : h^2*g''+p*(L*q-3*k)*g=0) :
    (3*k-h^2*g''/(p*g))/q = L := by field_simp; nlinarith [eq]

theorem fixed_green_identifies_source (p q k l m g h : ℂ) (hp : p ≠ 0) (hq : q ≠ 0) (hg : g ≠ 0)
    (hl : h+p*(l*q-3*k)*g=0) (hm : h+p*(m*q-3*k)*g=0) : l=m := by
  have z : p*g*q*(l-m)=0 := by linear_combination hl-hm
  simpa [mul_eq_zero, hp, hg, hq, sub_eq_zero] using z

theorem stationary_volume_elimination (F d dd ρ : ℝ) (s : 2*(F+ρ)+d=0) :
    ρ= -F-d/2 ∧ 4*(F+ρ)+4*d+dd=2*d+dd := by constructor <;> linarith

theorem second_cone_spectrum (d dd k m omega : ℝ) (hd : d ≠ 0)
    (hk : k=d/2) (hm : m=(2*d+dd)/2) (hw : omega=1+m/k) :
    omega=3+dd/d := by rw [hw,hk,hm]; field_simp; ring

theorem resonance_condition (d dd n : ℝ) (hd : d ≠ 0) :
    3+dd/d=n^2 ↔ (3-n^2)*d+dd=0 := by constructor <;> intro h <;> field_simp at * <;> nlinarith

theorem lorentzian_energy (v dv Vx H : ℝ) (kg : dv+2*H*v= -Vx) :
    v*dv+Vx*v= -2*H*v^2 := by rw [show dv= -Vx-2*H*v by linarith]; ring

theorem acceleration_bounded (a acc v V k : ℝ) (ha : 0 ≤ a)
    (energy : v^2/2+V ≤ -k^2) (einstein : acc=a*(V-v^2/2)) :
    acc+k^2*a ≤ 0 := by
  have b : V-v^2/2+k^2 ≤ 0 := by nlinarith [sq_nonneg v]
  nlinarith [mul_nonpos_of_nonneg_of_nonpos ha b]

theorem open_radius_bound (a speed energy k : ℝ) (energyBound : energy ≤ -k^2)
    (constraint : speed^2=1+a^2*energy) : (k*a)^2 ≤ 1 := by
  nlinarith [mul_le_mul_of_nonneg_left energyBound (sq_nonneg a), sq_nonneg speed]

theorem focus_derivative (a ap : ℝ → ℝ) (k t acc : ℝ)
    (h : HasDerivAt a (ap t) t) (hp : HasDerivAt ap acc t) :
    HasDerivAt (fun u => ap u*sin (k*u)-k*a u*cos (k*u))
       ((acc+k^2*a t)*sin (k*t)) t := by
  have lin : HasDerivAt (fun u : ℝ => k*u) k t := by simpa using (hasDerivAt_id t).const_mul k
  convert (hp.mul (lin.sin)).sub (((h.const_mul k).mul lin.cos)) using 1
  ring

/-- A regular, expanding open patch with negative initial energy must turn around by pi/(2k)
if its expanding solution survives to that time and the acceleration bound holds there. -/
theorem turnaround_by_quarter_period (a ap acc : ℝ → ℝ) (k : ℝ) (hk : 0<k)
    (a0 : a 0=0) (v0 : 0<ap 0)
    (h : ∀ t, HasDerivAt a (ap t) t) (hp : ∀ t, HasDerivAt ap (acc t) t)
    (bound : ∀ t∈Set.Icc 0 (π/(2*k)), acc t+k^2*a t ≤ 0) :
    ∃ t∈Set.Icc 0 (π/(2*k)), ap t=0 := by
  let T := π/(2*k)
  have hT : 0 ≤ T := le_of_lt (div_pos Real.pi_pos (by positivity))
  have kT : k*T=π/2 := by dsimp [T]; field_simp
  let J := fun t => ap t*sin (k*t)-k*a t*cos (k*t)
  have hj (t : ℝ) : HasDerivAt J ((acc t+k^2*a t)*sin (k*t)) t := focus_derivative a ap k t (acc t) (h t) (hp t)
  have mono : AntitoneOn J (Set.Icc 0 T) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc 0 T)
    · exact (fun t _ => (hj t).continuousAt.continuousWithinAt)
    · exact fun t _ => (hj t).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' : t∈Set.Icc 0 T := interior_subset ht
      rw [(hj t).deriv]
      apply mul_nonpos_of_nonpos_of_nonneg (bound t ht')
      apply Real.sin_nonneg_of_nonneg_of_le_pi (mul_nonneg hk.le ht'.1)
      calc k*t ≤ k*T := mul_le_mul_of_nonneg_left ht'.2 hk.le
           _ ≤ π := by rw [kT]; linarith [Real.pi_pos]
  have endSign := mono (Set.left_mem_Icc.mpr hT) (Set.right_mem_Icc.mpr hT) hT
  change ap T*sin (k*T)-k*a T*cos (k*T) ≤ ap 0*sin (k*0)-k*a 0*cos (k*0) at endSign
  simp [kT,a0] at endSign
  exact intermediate_value_Icc' hT (fun t _ => (hp t).continuousAt.continuousWithinAt) ⟨endSign,v0.le⟩

theorem transformed_mode_equation (y yp ypp s c mu : ℝ)
    (kg : s*ypp+2*c*yp+mu*s*y=0) :
    -s*y+2*c*yp+s*ypp+(1+mu)*(s*y)=0 := by linarith

theorem regular_second_cone_requires_node (omega limit : ℝ)
    (extendsMode : Real.sin (omega*π) = omega*Real.sin π*limit) :
    Real.sin (omega*π)=0 := by simpa using extendsMode

/-- A bounded continuous extension cannot hide a pole at the second coordinate zero. -/
theorem continuous_second_cone (y : ℝ → ℝ) (ω : ℝ) (cont : ContinuousAt y π)
    (mode : ∀ᶠ t in 𝓝[<] π, ω*sin t*y t=sin (ω*t)) : sin (ω*π)=0 := by
  have a : ContinuousAt (fun t => ω*sin t*y t) π :=
    (continuousAt_const.mul Real.continuous_sin.continuousAt).mul cont
  have b : ContinuousAt (fun t : ℝ => sin (ω*t)) π := by fun_prop
  have eq : ω*sin π*y π=sin (ω*π) := tendsto_nhds_unique_of_eventuallyEq
    (a.tendsto.mono_left nhdsWithin_le_nhds) (b.tendsto.mono_left nhdsWithin_le_nhds) mode
  simpa using eq.symm

theorem momentum_constraint (a v V H : ℝ) (einstein : H^2=1+a^2*(v^2/2+V)) :
    2*a^2*(H^2-1)= (a^2*v)^2+2*a^4*V := by rw [einstein]; ring

theorem ricci_amplification (v potential : ℝ) (kin : 6 ≤ v^2) (neg : potential ≤ -1) :
    6*potential-v^2 ≤ -12 := by linarith

theorem off_resonance (ω : ℝ) (lo : 4<ω) (hi : ω<5) : 0<sin (ω*π) := by
  have ht : ω*π=(ω-4)*π+2*π+2*π := by ring
  rw [ht, Real.sin_add_two_pi, Real.sin_add_two_pi]
  exact Real.sin_pos_of_pos_of_lt_pi (mul_pos (by linarith) Real.pi_pos)
    (by nlinarith [mul_pos (by linarith : 0<5-ω) Real.pi_pos])

/-- A smooth two-ended scalar perturbation must have a node at frequency times pi.
Only interior differential equations and endpoint regularity are used. -/
theorem oscillator_two_cones (z zp : ℝ → ℝ) (ω : ℝ)
    (hc : ContinuousOn z (Set.Icc 0 π)) (hpc : ContinuousOn zp (Set.Icc 0 π))
    (dz : ∀ t∈Set.Ioo 0 π, HasDerivAt z (zp t) t)
    (dp : ∀ t∈Set.Ioo 0 π, HasDerivAt zp (-ω^2*z t) t)
    (z0 : z 0=0) (zp0 : zp 0=1) (zend : z π=0) : sin (ω*π)=0 := by
  let W := fun t => zp t*sin (ω*(π-t))+ω*z t*cos (ω*(π-t))
  have wcont : ContinuousOn W (Set.Icc 0 π) := by
    dsimp [W]
    fun_prop
  have derivW (t : ℝ) (ht : t∈Set.Ioo 0 π) : HasDerivAt W 0 t := by
    have lin : HasDerivAt (fun u : ℝ => ω*(π-u)) (-ω) t := by
      simpa using (((hasDerivAt_id t).const_sub π).const_mul ω)
    convert ((dp t ht).mul lin.sin).add (((dz t ht).const_mul ω).mul lin.cos) using 1
    ring
  have diff : DifferentiableOn ℝ W (interior (Set.Icc 0 π)) := by
    rw [interior_Icc]
    exact fun t ht => (derivW t ht).differentiableAt.differentiableWithinAt
  have inc : MonotoneOn W (Set.Icc 0 π) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc 0 π) wcont diff
    intro t ht
    rw [interior_Icc] at ht
    rw [(derivW t ht).deriv]
  have dec : AntitoneOn W (Set.Icc 0 π) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc 0 π) wcont diff
    intro t ht
    rw [interior_Icc] at ht
    rw [(derivW t ht).deriv]
  have l := Set.left_mem_Icc.mpr Real.pi_pos.le
  have r := Set.right_mem_Icc.mpr Real.pi_pos.le
  have eq := le_antisymm (inc l r Real.pi_pos.le) (dec l r Real.pi_pos.le)
  simpa [W,z0,zp0,zend] using eq

theorem benchmark_second_cone_impossible (ω : ℝ) (lo : 4<ω) (hi : ω<5) :
    ¬(sin (ω*π)=0) := ne_of_gt (off_resonance ω lo hi)

theorem stationary_source_slope (d dd w : ℝ) (hd : 0<d) (hw : 1<w)
    (spectrum : w=3+dd/d) : -d-dd/2<0 := by
  have a : (w-1)*d=2*d+dd := by field_simp at spectrum; nlinarith
  nlinarith [mul_pos (sub_pos.mpr hw) hd]

theorem planck_and_circle_scale (L h M f : ℝ) (hL : L ≠ 0) (hh : h ≠ 0) :
    (L*h*f/M)/(L*h)=f/M := by
  by_cases hM : M=0
  · simp [hM]
  · field_simp

/-- A nondegenerate zero of dF/dlog h is enough to give a stationary AdS branch
with every sufficiently large integer frequency and hence no unique linear selection. -/
theorem infinite_linear_modes (d dd : ℝ → ℝ) (a b : ℝ) (hab : a≤b)
    (cont : ContinuousOn (fun x => d x/dd x) (Set.Icc a b))
    (atA : d a=0) (atB : 1/10000 ≤ d b/dd b) (pos : ∀ x∈Set.Icc a b, 0<dd x) :
    ∀ n : ℕ, 128≤n → ∃ x∈Set.Icc a b, 0<d x ∧ 3+dd x/d x=(n:ℝ)^2 := by
  intro n hn
  have hnr : (128:ℝ) ≤ (n:ℝ) := by exact_mod_cast hn
  have hd : (10000:ℝ) ≤ (n:ℝ)^2-3 := by nlinarith [sq_nonneg ((n:ℝ)-128)]
  have hd' : 0<(n:ℝ)^2-3 := by linarith
  have bounds : 1/((n:ℝ)^2-3) ∈ Set.Icc (d a/dd a) (d b/dd b) := by
    constructor
    · rw [atA,zero_div]
      positivity
    · exact (one_div_le_one_div_of_le (by norm_num : (0:ℝ)<10000) hd).trans atB
  obtain ⟨x,hx,eq⟩ := intermediate_value_Icc hab cont bounds
  change d x/dd x = 1/((n:ℝ)^2-3) at eq
  have hp := pos x hx
  have cross := (div_eq_div_iff hp.ne' hd'.ne').mp eq
  have dx : 0<d x := by
    by_contra! hh
    nlinarith [mul_nonpos_of_nonpos_of_nonneg hh hd'.le]
  refine ⟨x,hx,dx,?_⟩
  field_simp
  nlinarith [cross]

theorem distinct_source_levels (ρ ω : ℝ → ℝ) (I : Set ℝ) (inj : Set.InjOn ρ I)
    (a b n m : ℝ) (ha : a∈I) (hb : b∈I) (fa : ω a=n^2) (fb : ω b=m^2)
    (order : 0 ≤ n ∧ n < m) : ρ a ≠ ρ b := by
  intro eq
  have same := inj ha hb eq
  rw [same,fb] at fa
  nlinarith [mul_pos (sub_pos.mpr order.2) (by linarith : 0 < m+n)]

theorem simple_endpoint_jet (B C x : ℝ) :
    (B*x+C*x^2/2)-x*(B+C*x)= -C*x^2/2 := by ring

theorem second_order_metric_response (s c y yp ypp mu : ℝ)
    (kg : s*ypp+2*c*yp+mu*s*y=0) :
    -(2*s*c*y*yp+s^2*yp^2+s^2*y*ypp)/2=s^2*(mu*y^2-yp^2)/2 := by
  linear_combination (-s*y/2)*kg

theorem cubic_projection_identity (s c y yp ypp mu : ℝ)
    (kg : s*ypp+2*c*yp+mu*s*y=0) :
    2*s*c*yp*y^3+s^2*ypp*y^3+3*s^2*y^2*yp^2=3*s^2*y^2*yp^2-mu*s^2*y^4 := by
  linear_combination (s*y^3)*kg

theorem odd_integral_reduction (I J : ℝ) (hI : I=π) (hJ : J=π) :
    (3*I-J)/4=π/2 := by rw [hI,hJ];ring

theorem odd_cubic_obstruction (n g : ℝ) (hn : 0<n) (hg : g≠0) :
    -π*g/(4*n^3)≠0 := by exact div_ne_zero (mul_ne_zero (neg_ne_zero.mpr Real.pi_ne_zero) hg) (mul_ne_zero (by norm_num) (pow_ne_zero _ hn.ne'))

theorem detuning_resolves_projection (slope forcing : ℝ) (hs : slope≠0) :
    ∃! δ : ℝ, slope*δ+forcing=0 := by
  refine ⟨-forcing/slope,by field_simp; ring,?_⟩
  intro q h
  field_simp
  linarith [mul_comm slope q]

/-- The regular Dirichlet kernel for odd sine harmonics, including the endpoints. -/
def oddKernel : ℕ → ℝ → ℝ
  | 0, _ => 1
  | n+1, t => oddKernel n t + 2*cos ((2*((n:ℝ)+1))*t)

theorem odd_kernel_identity (n : ℕ) (t : ℝ) :
    sin t*oddKernel n t=sin ((2*(n:ℝ)+1)*t) := by
  induction n with
  | zero => simp [oddKernel]
  | succ n ih =>
    rw [oddKernel,mul_add,ih]
    push_cast
    have p : (2*((n:ℝ)+1)+1)*t=2*((n:ℝ)+1)*t+t := by ring
    have m : (2*(n:ℝ)+1)*t=2*((n:ℝ)+1)*t-t := by ring
    rw [p,m,Real.sin_add,Real.sin_sub]
    ring

theorem cosine_even_integral (n : ℕ) :
    (∫ t in (0:ℝ)..π, cos ((2*((n:ℝ)+1))*t))=0 := by
  let k := 2*((n:ℝ)+1)
  have hn : k≠0 := by dsimp [k]; positivity
  have hp (x : ℝ) : HasDerivAt (fun t : ℝ => sin (k*t)/k) (cos (k*x)) x := by
    have lin : HasDerivAt (fun t : ℝ => k*t) k x := by simpa using (hasDerivAt_id x).const_mul k
    convert lin.sin.div_const k using 1
    field_simp
  change (∫ t in (0:ℝ)..π, cos (k*t))=0
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hp t) ((by fun_prop : Continuous (fun t : ℝ => cos (k*t))).intervalIntegrable 0 π)]
  have kk : k=(2*(n+1):ℕ) := by dsimp [k];push_cast;ring
  rw [kk, Real.sin_nat_mul_pi]
  simp

theorem odd_kernel_continuous (n : ℕ) : Continuous (oddKernel n) := by
  induction n with
  | zero => exact continuous_const
  | succ n ih => exact ih.add (continuous_const.mul (Real.continuous_cos.comp (continuous_const.mul continuous_id)))

theorem odd_kernel_integral (n : ℕ) : (∫ t in (0:ℝ)..π, oddKernel n t)=π := by
  induction n with
  | zero => simp [oddKernel]
  | succ n ih =>
    change (∫ t in (0:ℝ)..π, oddKernel n t+2*cos ((2*((n:ℝ)+1))*t))=π
    rw [intervalIntegral.integral_add ((odd_kernel_continuous n).intervalIntegrable 0 π)
      ((by fun_prop : Continuous (fun t : ℝ => 2*cos ((2*((n:ℝ)+1))*t))).intervalIntegrable 0 π),
      intervalIntegral.integral_const_mul, cosine_even_integral, ih]
    ring

theorem odd_cube_kernel (n : ℕ) (t : ℝ) :
    sin t*((3*oddKernel n t-oddKernel (3*n+1) t)/4)=(sin ((2*(n:ℝ)+1)*t))^3 := by
  have m := odd_kernel_identity (3*n+1) t
  push_cast at m
  have h : (2*(3*(n:ℝ)+1)+1)*t=3*((2*(n:ℝ)+1)*t) := by ring
  rw [h,Real.sin_three_mul] at m
  linear_combination (3/4:ℝ)*(odd_kernel_identity n t)-(1/4:ℝ)*m

theorem direct_odd_residue (n : ℕ) :
    (3*(∫ t in (0:ℝ)..π, oddKernel n t)-(∫ t in (0:ℝ)..π, oddKernel (3*n+1) t))/4=π/2 := by
  rw [odd_kernel_integral,odd_kernel_integral];ring

/-- Absolute Casimir bounds on a long circle imply a bound on any stationary four-dimensional source. -/
theorem long_circle_density_bound (F D ρ K : ℝ) (hf : |F| ≤ K) (hd : |D| ≤ 8*K)
    (stat : ρ= -F-D/2) : |ρ| ≤ 5*K := by
  obtain ⟨fl,fu⟩ := abs_le.mp hf
  obtain ⟨dl,du⟩ := abs_le.mp hd
  apply abs_le.mpr
  constructor <;> linarith

/-- A source bound from the parent selects a window whose whole lower-well branch is off resonance. -/
theorem incompatible_parent_and_linear_cone (ρ ω : ℝ) (parent : |ρ| ≤ 16)
    (certified : |ρ| ≤ 10^20 → 4<ω ∧ ω<5) : sin (ω*π) ≠ 0 := by
  have w := certified (parent.trans (by norm_num))
  exact (off_resonance ω w.1 w.2).ne'


/-- A logarithmic Euler operator isolates departures from a two-power compact vacuum energy. -/
theorem scaling_residual (p q F d dd ρ w : ℝ) (hd : d ≠ 0) (stat : ρ= -F-d/2)
    (freq : w=3+dd/d) :
    (w-(1+(p+2)*(q+2)/2))*d=(dd-(p+q)*d+p*q*F)+p*q*ρ := by
  rw [stat,freq]
  field_simp
  ring

theorem two_powers_annihilated (p q a b : ℝ) :
    (p^2*a+q^2*b)-(p+q)*(p*a+q*b)+p*q*(a+b)=0 := by ring

theorem fifth_resonance_residual (F d dd ρ w : ℝ) (hd : d ≠ 0)
    (stat : ρ= -F-d/2) (freq : w=3+dd/d) :
    w=25 ↔ 24*ρ= -(dd-10*d+24*F) := by
  have H := scaling_residual 4 6 F d dd ρ w hd stat freq
  norm_num at H
  constructor
  · intro eq; rw [eq] at H; linarith
  · intro eq
    have hz : (w-25)*d=0 := by linarith
    exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right hd)

theorem eighth_power_sets_source (a b c ρ : ℝ)
    (fifth : 24*ρ= -((16*a+36*b+64*c)-10*(4*a+6*b+8*c)+24*(a+b+c))) :
    ρ= -c/3 := by linarith

theorem protected_mode_obstructed_at_second_order (g : ℝ) (hg : g=168*sqrt 2) :
    -π*g/(4*5^3) ≠ 0 := by
  rw [hg]
  exact div_ne_zero (mul_ne_zero (neg_ne_zero.mpr Real.pi_ne_zero) (by positivity)) (by norm_num)


end SolarBoundary

#print axioms SolarBoundary.boost_cancellation
#print axioms SolarBoundary.decay_bound
#print axioms SolarBoundary.majorana_angle_sum
#print axioms SolarBoundary.variance_two
#print axioms SolarBoundary.fixed_volume_ratio
#print axioms SolarBoundary.sector_derivative
#print axioms SolarBoundary.stationary_sector_iff
#print axioms SolarBoundary.unique_supported_volume
#print axioms SolarBoundary.physical_shift_vs_scheme
#print axioms SolarBoundary.unrestricted_counterterm
#print axioms SolarBoundary.lapse_volume_insertion
#print axioms SolarBoundary.action_source_derivative
#print axioms SolarBoundary.causal_height
#print axioms SolarBoundary.relative_action_insufficient
#print axioms SolarBoundary.inverse_wdw
#print axioms SolarBoundary.fixed_green_identifies_source
#print axioms SolarBoundary.stationary_volume_elimination
#print axioms SolarBoundary.second_cone_spectrum
#print axioms SolarBoundary.resonance_condition
#print axioms SolarBoundary.lorentzian_energy
#print axioms SolarBoundary.acceleration_bounded
#print axioms SolarBoundary.open_radius_bound
#print axioms SolarBoundary.focus_derivative
#print axioms SolarBoundary.turnaround_by_quarter_period
#print axioms SolarBoundary.transformed_mode_equation
#print axioms SolarBoundary.regular_second_cone_requires_node
#print axioms SolarBoundary.continuous_second_cone
#print axioms SolarBoundary.momentum_constraint
#print axioms SolarBoundary.ricci_amplification
#print axioms SolarBoundary.off_resonance
#print axioms SolarBoundary.oscillator_two_cones
#print axioms SolarBoundary.benchmark_second_cone_impossible
#print axioms SolarBoundary.stationary_source_slope
#print axioms SolarBoundary.planck_and_circle_scale
#print axioms SolarBoundary.infinite_linear_modes
#print axioms SolarBoundary.distinct_source_levels
#print axioms SolarBoundary.simple_endpoint_jet
#print axioms SolarBoundary.second_order_metric_response
#print axioms SolarBoundary.cubic_projection_identity
#print axioms SolarBoundary.odd_integral_reduction
#print axioms SolarBoundary.odd_cubic_obstruction
#print axioms SolarBoundary.detuning_resolves_projection
#print axioms SolarBoundary.odd_kernel_identity
#print axioms SolarBoundary.cosine_even_integral
#print axioms SolarBoundary.odd_kernel_continuous
#print axioms SolarBoundary.odd_kernel_integral
#print axioms SolarBoundary.odd_cube_kernel
#print axioms SolarBoundary.direct_odd_residue
#print axioms SolarBoundary.long_circle_density_bound
#print axioms SolarBoundary.incompatible_parent_and_linear_cone
#print axioms SolarBoundary.scaling_residual
#print axioms SolarBoundary.two_powers_annihilated
#print axioms SolarBoundary.fifth_resonance_residual
#print axioms SolarBoundary.eighth_power_sets_source
#print axioms SolarBoundary.protected_mode_obstructed_at_second_order
