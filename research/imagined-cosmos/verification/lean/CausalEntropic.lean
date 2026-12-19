import Mathlib.Tactic

/-!
Causal Entropic Principle recomputation (COSMOS-CAUSAL-ENTROPIC-20261211).
`radius_le_half`: the causal diamond's comoving radius `min s (Δ - s)` never exceeds half the conformal lifetime.
`flat_weight`: an entropy production `K / ρ` that scales as `1/ρ` gives the weight `ρ * (K / ρ) = K`, independent of `ρ`
(the paper's eq. 4.3).
`mmax_antitone`: the largest surviving stellar mass `M_max(Δt) = (10 / max(Δt, 10⁻⁴))^(2/5)` (Δt in Gyr, eq. 3.20) does
not increase with age; it is stated through fifth powers, `M_max^5 = (10 / max(Δt, 10⁻⁴))^2`, with `M_max ≥ 0` for the
younger age (the older one's sign follows).
`cap_continuous`: the cap of 100 solar masses below 10⁵ yr joins the power law, `100^5 = (10 / 10⁻⁴)^2`.
-/

namespace CausalEntropic

theorem radius_le_half (s Δ : ℝ) : min s (Δ - s) ≤ Δ / 2 := by
  have h1 := min_le_left s (Δ - s)
  have h2 := min_le_right s (Δ - s)
  linarith

theorem flat_weight (ρ K : ℝ) (hρ : 0 < ρ) : ρ * (K / ρ) = K := by
  have h : ρ ≠ 0 := hρ.ne'
  field_simp

theorem mmax_antitone (a b ma mb : ℝ) (ha : 0 < a) (hab : a ≤ b) (hma : 0 ≤ ma)
    (hA : ma ^ 5 = (10 / max a (1 / 10000)) ^ 2) (hB : mb ^ 5 = (10 / max b (1 / 10000)) ^ 2) : mb ≤ ma := by
  have h0 : (0 : ℝ) < max a (1 / 10000) := lt_max_of_lt_left ha
  have h1 : max a (1 / 10000) ≤ max b (1 / 10000) := max_le_max hab le_rfl
  have h2 : 10 / max b (1 / 10000) ≤ 10 / max a (1 / 10000) := div_le_div_of_nonneg_left (by norm_num) h0 h1
  have h3 : (0 : ℝ) ≤ 10 / max b (1 / 10000) := div_nonneg (by norm_num) (le_trans h0.le h1)
  have h4 : mb ^ 5 ≤ ma ^ 5 := by
    rw [hA, hB]
    exact pow_le_pow_left₀ h3 h2 2
  by_contra hlt
  have h5 : ma ^ 5 < mb ^ 5 := pow_lt_pow_left₀ (not_le.mp hlt) hma (by norm_num)
  linarith

theorem cap_continuous : (100 : ℝ) ^ 5 = (10 / (1 / 10000)) ^ 2 := by
  norm_num

end CausalEntropic
