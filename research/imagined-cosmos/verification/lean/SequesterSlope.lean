import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Tactic

/-! The complete sequestering universe: a field on a linear slope in a closed universe with dust
and radiation. Lengths and times in units of the matter length, `x` the field in reduced Planck
masses, `y = x'`, slope `sig`, expansion rate `h`, and `u = 1/a`:
    h² = u³ + r u⁴ + y²/6 + sig x - u²,   y' = -3 h y - 3 sig. -/
namespace SequesterSlope

/-- The field momentum `a³ y` falls at the rate `3 sig a³`. Integrated over the whole history, the
momentum at the crunch is `-3 sig` times the four-volume. -/
theorem momentum_derivative (a y : ℝ → ℝ) (t h sig : ℝ)
    (ha : HasDerivAt a (a t * h) t) (hy : HasDerivAt y (-3*h*y t - 3*sig) t) :
    HasDerivAt (fun s => a s * a s * a s * y s) (-3*sig*(a t * a t * a t)) t := by
  have h3 : HasDerivAt (fun s => a s * a s * a s * y s)
      (((a t * h * a t + a t * (a t * h)) * a t + a t * a t * (a t * h)) * y t
        + a t * a t * a t * (-3*h*y t - 3*sig)) t := ((ha.mul ha).mul ha).mul hy
  have e : -3*sig*(a t * a t * a t)
      = ((a t * h * a t + a t * (a t * h)) * a t + a t * a t * (a t * h)) * y t
        + a t * a t * a t * (-3*h*y t - 3*sig) := by ring
  rw [e]
  exact h3

/-- With the Friedmann constraint and the acceleration equation, `a³ h` changes at the rate
`3/2 + r/a + 3 sig a³ x - 2 a`: the potential can be traded for curvature. -/
theorem rate_identity (a hh : ℝ → ℝ) (t r sig xv yv u : ℝ) (hu : u * a t = 1)
    (ha : HasDerivAt a (a t * hh t) t)
    (hH : HasDerivAt hh (-u^3/2 - r*u^4 - yv^2/3 + sig*xv - hh t^2) t)
    (hc : hh t^2 = u^3 + r*u^4 + yv^2/6 + sig*xv - u^2) :
    HasDerivAt (fun s => a s * a s * a s * hh s)
      (3/2 + r*u + 3*sig*(a t * a t * a t)*xv - 2*a t) t := by
  have h3 : HasDerivAt (fun s => a s * a s * a s * hh s)
      (((a t * hh t * a t + a t * (a t * hh t)) * a t + a t * a t * (a t * hh t)) * hh t
        + a t * a t * a t * (-u^3/2 - r*u^4 - yv^2/3 + sig*xv - hh t^2)) t :=
    ((ha.mul ha).mul ha).mul hH
  have e : 3/2 + r*u + 3*sig*(a t * a t * a t)*xv - 2*a t
      = ((a t * hh t * a t + a t * (a t * hh t)) * a t + a t * a t * (a t * hh t)) * hh t
        + a t * a t * a t * (-u^3/2 - r*u^4 - yv^2/3 + sig*xv - hh t^2) := by
    linear_combination (-((3/2 + r*u)*((u*a t)^2 + u*a t + 1) - 2*a t*(u*a t + 1))) * hu
      + (-2*a t^3) * hc
  rw [e]
  exact h3

/-- Where the field's kinetic energy is all that counts, `h = -|y|/√6` (`s = √6`), and the volume
`v = a³` falls at the constant rate `3 p/√6`, with `p = a³ |y|` the momentum. -/
theorem volume_rate (v h yabs p s : ℝ) (hh : h*s = -yabs) (hp : v*yabs = p) :
    (3*v*h)*s = -(3*p) := by
  linear_combination 3*v*hh - 3*hp

/-- There the density is `p²/(6 v²)`: `rho v²` is constant, so `rho'/rho = -2 v'/v`. -/
theorem density_rate (rho rho' v v' : ℝ) (hv : v ≠ 0) (h : rho'*v^2 + 2*rho*v*v' = 0) :
    rho'*v = -2*v'*rho := by
  have h1 : v*(rho'*v + 2*v'*rho) = 0 := by linear_combination h
  rcases mul_eq_zero.mp h1 with h2 | h2
  · exact absurd h2 hv
  · linarith

/-- Hence the kinetic part of the constraint, growing at `K = P²/(3 v)`, gains `p/(3√6)` for each
unit of `ln rho`, which grows at `L = 2 c/v`, with `c = √(3/2) p` the rate of the volume. -/
theorem log_rate (P p c s v K L : ℝ) (hv : 0 < v) (hp : 0 < p) (hpP : p^2 = P^2) (hc : 0 < c)
    (hcc : c^2 = 3/2*P^2) (hs : 0 < s) (hss : s^2 = 6) (hK : K*(3*v) = P^2) (hL : L*v = 2*c) :
    K*(3*s) = p*L := by
  have h1 : (c*s - 3*p)*(c*s + 3*p) = 0 := by
    linear_combination s^2 * hcc + (3/2*P^2) * hss - 9 * hpP
  have h2 : 0 < c*s := mul_pos hc hs
  have hcs : c*s = 3*p := by
    rcases mul_eq_zero.mp h1 with h | h
    · linarith
    · linarith
  have h6 : (p*s - 2*c)*s = 0 := by linear_combination p * hss - 2 * hcs
  have h7 : p*s = 2*c := by
    rcases mul_eq_zero.mp h6 with h | h
    · linarith
    · exact absurd h hs.ne'
  have h8 : (K*(3*s) - p*L)*v = 0 := by linear_combination s * hK - p * hL + p * h7 - s * hpP
  rcases mul_eq_zero.mp h8 with h | h
  · linarith
  · exact absurd h hv.ne'

/-- The constraint is linear in `l = ln rho_cut` there, with positive slope `g`: exactly one
cutoff solves it. -/
theorem one_cutoff (C0 g : ℝ) (hg : 0 < g) : ∃! l : ℝ, C0 + g*l = 0 := by
  have h1 : g * g⁻¹ = 1 := mul_inv_cancel₀ hg.ne'
  refine ⟨-C0 * g⁻¹, ?_, ?_⟩
  · show C0 + g*(-C0 * g⁻¹) = 0
    linear_combination (-C0) * h1
  · intro l hl
    have hl' : C0 + g*l = 0 := hl
    have h2 : g * (l - -C0 * g⁻¹) = 0 := by linear_combination hl' + C0 * h1
    rcases mul_eq_zero.mp h2 with h | h
    · exact absurd h hg.ne'
    · linarith

/-- With slope `g = p/(3√6)` and the constraint `Ce` evaluated where `ln rho = Le`, that cutoff is
`Le - d` with `d = 3√6 Ce/p`. -/
theorem solving_cutoff (Ce p s g d Le : ℝ) (hp : 0 < p) (hg : g*(3*s) = p) (hd : d*p = 3*s*Ce) :
    Ce + g*((Le - d) - Le) = 0 := by
  have h : (Ce + g*((Le - d) - Le))*p = 0 := by linear_combination (-g) * hd - Ce * hg
  rcases mul_eq_zero.mp h with h1 | h1
  · exact h1
  · exact absurd h1 hp.ne'

/-- The rate identity integrated over the whole history (`E` the final value of `a³ h`, `T` the
lifetime, `Q = ∫ dτ/a`, `W = ∫ a dτ`, `B = ∫ a³ x dτ`) with the kinetic ending `E = -p/√6` removes
the potential from the constraint `C = Kin - 4 sig B - T`: every term but the curvature term `W`
is positive. -/
theorem constraint_without_potential (C Kin sig B T r Q W E p s : ℝ) (hC : C = Kin - 4*sig*B - T)
    (hE : E = 3/2*T + r*Q + 3*sig*B - 2*W) (hEs : E*s = -p) :
    C*s = (Kin + T + 4/3*r*Q - 8/3*W)*s + 4/3*p := by
  linear_combination s * hC + (4/3*s) * hE - (4/3) * hEs

/-- Without matter and curvature the rate identity reads `(a³ h)' = 3 sig a³ x`. With the momentum
`p = 3 sig Vol` and the kinetic ending, the volume average of the field is `-1/√6`. -/
theorem flat_field_mean (sig Vol B E p s : ℝ) (hsig : 0 < sig) (hP : p = 3*sig*Vol)
    (hB : 3*sig*B = E) (hE : E*s = -p) : B*s = -Vol := by
  have h : 3*sig*(B*s + Vol) = 0 := by linear_combination s * hB + hE - hP
  rcases mul_eq_zero.mp h with h1 | h1
  · linarith
  · linarith

/-- So the constraint of that universe, `Kin - 4 sig B`, is positive at every cutoff: it has no
solution. -/
theorem flat_field_no_solution (Kin sig Vol B s : ℝ) (hK : 0 ≤ Kin) (hsig : 0 < sig)
    (hV : 0 < Vol) (hs : 0 < s) (hB : B*s = -Vol) : 0 < Kin - 4*sig*B := by
  have hneg : B < 0 := by
    by_contra hcon
    have h1 : 0 ≤ B*s := mul_nonneg (not_lt.mp hcon) hs.le
    linarith
  have h2 : 0 < sig*(-B) := mul_pos hsig (neg_pos.mpr hneg)
  linarith

/-- Closed dust with a constant vacuum `U`, and `w = 1/a_t` at the turn, where `U = w² - w³`. The
acceleration there is `U - w³/2 = w²(1 - 3w/2)`: the turn is a recollapse when `a_t < 3/2`. -/
theorem turn_sign (w U : ℝ) (hU : U = w^2 - w^3) : U - w^3/2 = w^2*(1 - 3/2*w) := by
  rw [hU]
  ring

/-- Such a universe never accelerates: at every `a ≤ a_t` (`u = 1/a ≥ w`) the acceleration
`U - u³/2` is negative. -/
theorem no_acceleration_constant_vacuum (u w U : ℝ) (hw : 2/3 < w) (huw : w ≤ u)
    (hU : U = w^2 - w^3) : U - u^3/2 < 0 := by
  have hw0 : 0 < w := by linarith
  have hu0 : 0 < u := by linarith
  have h1 : 0 ≤ (u - w)*(u^2 + u*w + w^2) :=
    mul_nonneg (by linarith) (by linarith [sq_nonneg u, sq_nonneg w, mul_pos hu0 hw0])
  have h2 : w^2*(1 - 3/2*w) < 0 := mul_neg_of_pos_of_neg (pow_pos hw0 2) (by linarith)
  rw [hU]
  linarith

/-- The regular start in the dust era: `x = x_i - sig t²/2` has velocity `-sig t`. -/
theorem start_velocity (xi sig t : ℝ) :
    HasDerivAt (fun s => xi - sig*(s*s)/2) (-(sig*t)) t := by
  have h : HasDerivAt (fun s => xi - sig*(s*s)/2) (0 - sig*(1*t + t*1)/2) t :=
    (hasDerivAt_const t xi).sub
      ((((hasDerivAt_id' t).mul (hasDerivAt_id' t)).const_mul sig).div_const 2)
  have e : -(sig*t) = 0 - sig*(1*t + t*1)/2 := by ring
  rw [e]
  exact h

/-- That velocity changes at the rate `-sig`. -/
theorem start_acceleration (sig t : ℝ) : HasDerivAt (fun s => -(sig*s)) (-sig) t := by
  have h : HasDerivAt (fun s => -(sig*s)) (-(sig*1)) t := ((hasDerivAt_id' t).const_mul sig).neg
  have e : -sig = -(sig*1) := by ring
  rw [e]
  exact h

/-- With `h = 2/(3 t)` it solves `x'' + 3 h x' + 3 sig = 0`. -/
theorem start_dust (sig t h : ℝ) (hh : h*(3*t) = 2) : -sig + 3*h*(-(sig*t)) + 3*sig = 0 := by
  linear_combination (-sig) * hh

/-- In the radiation era, where `h = 1/(2 t)`, the start is `x = x_i - (3/5) sig t²`. -/
theorem start_radiation (sig t h : ℝ) (hh : h*(2*t) = 1) :
    -(6/5*sig) + 3*h*(-(6/5*sig*t)) + 3*sig = 0 := by
  linear_combination (-(9/5)*sig) * hh

end SequesterSlope
