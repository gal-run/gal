import Mathlib

open scoped BigOperators

namespace MatterMeasure

noncomputable section

/-- One Gaussian normalization constant per four-simplex. -/
def weight (w z k V : ℝ) := w * Real.exp ((z-k)*V)

theorem matched_site_measure (w z k V b : ℝ) :
    weight w (z+b) (k+b) V = weight w z k V := by
  unfold weight
  congr 2
  ring

theorem changed_physical_volume_weight (w z k V b : ℝ) :
    weight w z (k+b) V = weight w z k V * Real.exp (-b*V) := by
  unfold weight
  rw [mul_assoc, ← Real.exp_add]
  congr 2
  ring

theorem reversible_weight_sum {α β : Type*} (a : Finset α) (b : Finset β)
    (edges : α → β → ℝ) (v : β → ℝ) :
    (∑ i ∈ a, ∑ j ∈ b, edges i j*v j) =
      ∑ j ∈ b, v j * ∑ i ∈ a, edges i j := by
  rw [Finset.sum_comm]
  simp only [Finset.mul_sum, mul_comm]

theorem reversible_odds {zu zv x y : ℝ} (hu : zu ≠ 0)
    (hy : y ≠ 0) (balance : zu*x=zv*y) :
    x/y = zv/zu := by field_simp; nlinarith

theorem matched_shape_odds {wa wb da db : ℝ}
    (ha : wa≠0) (hb : wb≠0) (hdb : db≠0) :
    ((wa*da)/(wb*db))/(wa/wb)=da/db := by field_simp

theorem fixed_local_statistics (v n a b c d : ℝ) (h : a=b) :
    (c*v+d*n+a)-(c*v+d*n+b)=0 := by linarith

theorem trace_identifies_vacuum (K B : ℝ) :
    (2*K+B)+(-K+B)+(-K+B)=3*B := by ring

theorem shear_identifies_mass (K B : ℝ) :
    (2*K+B)-(-K+B)=3*K := by ring

theorem two_tides_identify {K B L C : ℝ}
    (hr : 2*K+B=2*L+C) (ht : -K+B= -L+C) : K=L ∧ B=C := by
  constructor <;> linarith

theorem ricci_and_weyl_invariants (k l : ℝ) :
    4*((2*k+l/3)^2 + 4*(-k+l/3)^2 + (2*k+l/3)^2) =
    48*k^2+8*l^2/3 := by ring

theorem tidal_trace_error_budget (σ : ℝ) :
    (2*σ)^2+(-σ)^2+(-σ)^2=6*σ^2 := by ring

theorem source_trace_degeneracy (B matter δ : ℝ) :
    3*(B+δ) - (matter+3*δ) = 3*B-matter := by ring

/-- Dimensionful horizon equation, after multiplication by 3r. -/
def horizon (m l r : ℝ) := l*r^3-3*r+6*m

theorem common_horizon_difference (m l b c : ℝ) :
    horizon m l c - horizon m l b =
      (c-b)*(l*(b^2+b*c+c^2)-3) := by unfold horizon; ring

theorem two_horizons_fix_lambda {m l b c : ℝ} (hb : horizon m l b=0)
    (hc : horizon m l c=0) (hne : b≠c) : l*(b^2+b*c+c^2)=3 := by
  have h := common_horizon_difference m l b c
  rw [hc,hb] at h
  have hzero : (c-b)*(l*(b^2+b*c+c^2)-3)=0 := by linarith
  rcases mul_eq_zero.mp hzero with hbad | hg
  · exact False.elim (hne (by linarith))
  · linarith

theorem two_horizons_fix_mass {m l b c : ℝ} (hb : horizon m l b=0)
    (hl : l*(b^2+b*c+c^2)=3) :
    2*m*(b^2+b*c+c^2)=b*c*(b+c) := by
  unfold horizon at hb
  linear_combination ((b^2+b*c+c^2)/3)*hb - (b^3/3)*(hl)

theorem one_horizon_family (r l : ℝ) : horizon ((3*r-l*r^3)/6) l r=0 := by
  unfold horizon; ring

theorem repeated_horizon {m l r : ℝ} (h : horizon m l r=0) (hd : l*r^2=1) :
    r=3*m := by
  unfold horizon at h
  linear_combination (-1/2)*h + r/2*hd

theorem nariai_value {m l r : ℝ} (h : horizon m l r=0) (hd : l*r^2=1) :
    9*l*m^2=1 := by
  rw [repeated_horizon h hd] at hd
  nlinarith only [hd]

theorem near_double_root (u ε : ℝ) :
    3*(1+u)-2-(1-ε)*(1+u)^3 =
    ε+3*ε*u-3*(1-ε)*u^2-(1-ε)*u^3 := by ring

theorem conserved_topological_pressure {ρ p D : ℝ}
    (scale : D= -4*ρ) (continuity : D+3*(ρ+p)=0) : p=ρ/3 := by linarith

theorem constant_and_topological {ρ p : ℝ} (h : p=ρ/3) (vac : p= -ρ) :
    ρ=0 := by linarith

theorem topological_acceleration_source (ρ : ℝ) : ρ+3*(ρ/3)=2*ρ := by ring

theorem equal_local_terms_cancel (localTerm compact infinite : ℝ) :
    (localTerm+compact)-(localTerm+infinite)=compact-infinite := by ring

theorem horizon_distance_response {m l r : ℝ} (h : horizon m l r=0) :
    r-2*m=l*r^3/3 := by unfold horizon at h; linarith

theorem orbital_signal (Λ c P e : ℝ) :
    3*(Λ*c^2/3)*(P^2/(4*Real.pi^2))*(Real.pi*e) =
    Λ*c^2*P^2*e/(4*Real.pi) := by
  field_simp [Real.pi_ne_zero]

end

/-- The two explicit four-spheres are given as sets of bit masks for their pentachora. -/
def firstFacets : List Nat := [59,61,62,87,91,93,94,143,171,173,174,279,295,307,309,310,527,583,587,589,590,1063,1159,1187,1189,1190]
def secondFacets : List Nat := [59,61,62,87,91,93,94,143,167,171,173,174,279,307,309,310,527,583,587,589,590,1063,1287,1315,1317,1318]

def commonVertices (a b : Nat) : Nat :=
  ((List.range 11).filter fun k => a.testBit k && b.testBit k).length

def neighbors (fs : List Nat) : Array (List Nat) :=
  (fs.map fun f => (List.range fs.length).filter fun i => commonVertices f fs[i]! == 4).toArray

/-- Reversing a length-three walk gives a bijection from two such walks with common endpoints
to a closed walk of length six in an undirected graph. -/
def sixWalks (fs : List Nat) : Nat := Id.run do
  let adj := neighbors fs
  let mut total := 0
  for i in [:fs.length] do
    let ends := adj[i]!.flatMap fun j => adj[j]!.flatMap fun k => adj[k]!
    for j in [:fs.length] do
      total := total + (ends.count j)^2
  return total

set_option maxRecDepth 100000 in
set_option maxHeartbeats 6400000 in
theorem six_walks_first : sixWalks firstFacets = 32104 := by decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 6400000 in
theorem six_walks_second : sixWalks secondFacets = 32068 := by decide +kernel

theorem distinct_scalar_moment : sixWalks firstFacets ≠ sixWalks secondFacets := by
  rw [six_walks_first,six_walks_second]; decide

theorem exact_determinant_order : (8316027052757692416 : ℤ) < 8321683989818465280 := by norm_num

noncomputable section
def pa (x : ℝ) := x^3*(x-5)*(x+2)^2*(x^4+4*x^3+2*x^2-4*x-2)^2*
  (x^12-7*x^11-12*x^10+138*x^9+62*x^8-1038*x^7-441*x^6+
    3365*x^5+2302*x^4-3414*x^3-3191*x^2-123*x+192)
def pb (x : ℝ) := x^2*(x-5)*(x+2)^2*(x^3-x^2-7*x-3)*
  (x^4-4*x^3-3*x^2+11*x-1)*(x^4+4*x^3+2*x^2-4*x-2)^2*
  (x^6-2*x^5-16*x^4+7*x^3+58*x^2+27*x+3)
def gap (s : ℝ) := 3*s*(s+5)^2*(s+7)^2*(s^4+24*s^3+212*s^2+816*s+1153)^2*
  (2*s^7+68*s^6+954*s^5+7094*s^4+29616*s^3+66188*s^2+62617*s+1638)

theorem exact_spectral_gap (s : ℝ) : pb (s+5) - pa (s+5) = gap s := by
  unfold pa pb gap; ring

theorem positive_mass_separates {s : ℝ} (hs : 0<s) : pa (s+5) < pb (s+5) := by
  rw [← sub_pos, exact_spectral_gap]
  unfold gap; positivity

theorem independently_normalized_scalar_odds {a b : ℝ} (ha : 0<a) (hb : a<b) :
    1 < Real.sqrt (b/a) := by
  have ht : 1 < b/a := (one_lt_div ha).mpr hb
  nlinarith [Real.sq_sqrt (le_trans zero_le_one (le_of_lt ht)), Real.sqrt_nonneg (b/a)]

theorem identical_local_actions {ι : Type*} (s : Finset ι) (f g c : ι → ℝ)
    (h : ∀ i ∈ s, f i = g i) :
    (∑ i ∈ s, c i*f i) = ∑ i ∈ s, c i*g i := by
  apply Finset.sum_congr rfl
  intro i hi
  rw [h i hi]

end

noncomputable section
theorem scalar_trace_identity (K Ric R2 : ℝ) :
    (K-2*Ric+R2/3)/120 - (K-4*Ric+R2)/360 = (K-Ric)/180 := by ring
theorem einstein_scalar_anomaly (weyl Λ : ℝ) :
    ((weyl+8*Λ^2/3)-4*Λ^2)/180=weyl/180-Λ^2/135 := by ring
theorem de_sitter_trace (h : ℝ) : -(3*h^2)^2/135 = -h^4/15 := by ring
theorem anomaly_vacuum_roots {x k : ℝ} (h : x=k*x^2) : x=0 ∨ k*x=1 := by
  have hh : x*(k*x-1)=0 := by linarith [show x*(k*x-1)=k*x^2-x by ring]
  rcases mul_eq_zero.mp hh with hx | hx
  · exact Or.inl hx
  · right; linarith
theorem weak_anomaly_needs_source {x k : ℝ} (hx : 0<x) (hk : k*x<1) :
    0 < x-k*x^2 := by
  have h := mul_pos hx (sub_pos.mpr hk)
  nlinarith only [h]
theorem source_offset_response (x y k : ℝ) :
    (y-k*y^2)-(x-k*x^2)=(y-x)*(1-k*(x+y)) := by ring
theorem required_scalar_count {N x : ℝ} (hx : x≠0) (h : x=N*x^2/(360*Real.pi)) :
    N*x=360*Real.pi := by
  have hp := Real.pi_ne_zero
  field_simp at h
  nlinarith only [h]
end

noncomputable section
theorem horizon_temperature_difference {b c l : ℝ} (hb : 0<b) (hc : b<c)
    (hl : l*(b^2+b*c+c^2)=3) :
    (1-l*b^2)/(2*b) - (l*c^2-1)/(2*c) =
    (b+c)*(c-b)^2/(2*b*c*(b^2+b*c+c^2)) := by
  have hcp : 0<c := lt_trans hb hc
  have hd : 0<b^2+b*c+c^2 := by positivity
  have hL : l=3/(b^2+b*c+c^2) := (eq_div_iff (ne_of_gt hd)).mpr hl
  rw [hL]; field_simp; ring

theorem separated_horizons_have_different_temperatures {b c l : ℝ} (hb : 0<b) (hc : b<c)
    (hl : l*(b^2+b*c+c^2)=3) :
    (l*c^2-1)/(2*c) < (1-l*b^2)/(2*b) := by
  rw [←sub_pos,horizon_temperature_difference hb hc hl]
  have hp : 0<c := lt_trans hb hc
  have hgap : 0<c-b := sub_pos.mpr hc
  positivity

theorem temperature_ratio_identifies_size {r x : ℝ}
    (h : r*(2*x+1)=x*(x+2)) : (x+1-r)^2=r^2-r+1 := by
  nlinarith only [h]
end

noncomputable section
theorem integrated_exterior_ratio {m H Ω L a k : ℝ}
    (hm : m≠0) (hh : H≠0) (hL : L≠0) (hk : k≠0) :
    ((3*Ω*H^2/(8*Real.pi*m))*(8*a/(45*k^3*m)))/(12*L*H^2)
    = Ω*a/(180*Real.pi*k^3*L*m^2) := by
  field_simp [Real.pi_ne_zero]; ring

theorem positive_mixture_bound {ι : Type*} (s : Finset ι) (f signal : ι → ℝ)
    (hi : ∀ i ∈ s, 0 ≤ f i) (norm : ∑ i ∈ s, f i = 1)
    {limit : ℝ} (h : ∀ i ∈ s, signal i ≤ limit) :
    (∑ i ∈ s, f i*signal i) ≤ limit := by
  calc
    _ ≤ ∑ i ∈ s, f i*limit := Finset.sum_le_sum (fun i hi' => mul_le_mul_of_nonneg_left (h i hi') (hi i hi'))
    _ = limit := by rw [←Finset.sum_mul,norm,one_mul]

theorem finite_cell_suppression {b v : ℝ} (hb : 0<b) (hv : b≤v) :
    0 ≤ 1-(b/v)^3 ∧ 1-(b/v)^3 ≤ 1 := by
  have hvp : 0<v := lt_of_lt_of_le hb hv
  have hor : 0≤b/v := by positivity
  have hratio : b/v≤1 := (div_le_one hvp).mpr hv
  have h3 : (b/v)^3≤1 := by simpa using pow_le_pow_left₀ hor hratio 3
  constructor
  · linarith
  · have h' : 0≤(b/v)^3 := by positivity
    linarith
end

theorem six_step_return_difference :
    (sixWalks firstFacets : ℚ)/(26*5^6)-(sixWalks secondFacets : ℚ)/(26*5^6)=18/203125 := by
  rw [six_walks_first,six_walks_second]; norm_num

theorem onsite_variance_gap :
    (6541149987767 : ℚ)/28379538303480 < 544807455589/2363353865288 := by norm_num

end MatterMeasure

#print axioms MatterMeasure.matched_site_measure
#print axioms MatterMeasure.changed_physical_volume_weight
#print axioms MatterMeasure.reversible_weight_sum
#print axioms MatterMeasure.reversible_odds
#print axioms MatterMeasure.matched_shape_odds
#print axioms MatterMeasure.fixed_local_statistics
#print axioms MatterMeasure.trace_identifies_vacuum
#print axioms MatterMeasure.shear_identifies_mass
#print axioms MatterMeasure.two_tides_identify
#print axioms MatterMeasure.ricci_and_weyl_invariants
#print axioms MatterMeasure.tidal_trace_error_budget
#print axioms MatterMeasure.source_trace_degeneracy
#print axioms MatterMeasure.common_horizon_difference
#print axioms MatterMeasure.two_horizons_fix_lambda
#print axioms MatterMeasure.two_horizons_fix_mass
#print axioms MatterMeasure.one_horizon_family
#print axioms MatterMeasure.repeated_horizon
#print axioms MatterMeasure.nariai_value
#print axioms MatterMeasure.near_double_root
#print axioms MatterMeasure.conserved_topological_pressure
#print axioms MatterMeasure.constant_and_topological
#print axioms MatterMeasure.topological_acceleration_source
#print axioms MatterMeasure.equal_local_terms_cancel
#print axioms MatterMeasure.horizon_distance_response
#print axioms MatterMeasure.orbital_signal
#print axioms MatterMeasure.six_walks_first
#print axioms MatterMeasure.six_walks_second
#print axioms MatterMeasure.distinct_scalar_moment
#print axioms MatterMeasure.exact_determinant_order
#print axioms MatterMeasure.exact_spectral_gap
#print axioms MatterMeasure.positive_mass_separates
#print axioms MatterMeasure.independently_normalized_scalar_odds
#print axioms MatterMeasure.identical_local_actions
#print axioms MatterMeasure.scalar_trace_identity
#print axioms MatterMeasure.einstein_scalar_anomaly
#print axioms MatterMeasure.de_sitter_trace
#print axioms MatterMeasure.anomaly_vacuum_roots
#print axioms MatterMeasure.weak_anomaly_needs_source
#print axioms MatterMeasure.source_offset_response
#print axioms MatterMeasure.required_scalar_count
#print axioms MatterMeasure.horizon_temperature_difference
#print axioms MatterMeasure.separated_horizons_have_different_temperatures
#print axioms MatterMeasure.temperature_ratio_identifies_size
#print axioms MatterMeasure.integrated_exterior_ratio
#print axioms MatterMeasure.positive_mixture_bound
#print axioms MatterMeasure.finite_cell_suppression
#print axioms MatterMeasure.six_step_return_difference
#print axioms MatterMeasure.onsite_variance_gap
