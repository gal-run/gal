import Mathlib

/-!
# Imagined Cosmos census: holographic / agegraphic dark energy, bookkeeping

Claim: rho_DE ~ Mp^2 / L^2 with L a horizon scale derives the observed
scale. Bookkeeping questions: with L free, is every density realised;
with L = 1/H, what exactly is the density (today's H in disguise); is
the H-map a bijection (input equals observation); exact ratio under a
relative H change. Scope: scalar bookkeeping only; entropy/saturation
bounds, the choice between Hubble/agegraphic/conformal L, and dynamics
are out of scope and named, never discharged.
-/

namespace ImaginedCosmos.Census.Holo

/-- Holographic density Mp^2 / L^2 at horizon scale L. -/
noncomputable def holoRho (Mp L : ℝ) : ℝ := Mp ^ 2 / L ^ 2

/-- With L free, every positive density is realised (kill form). -/
theorem holo_L_free (Mp : ℝ) (hMp : 0 < Mp) :
    ∀ rho : ℝ, 0 < rho → ∃ L : ℝ, 0 < L ∧ holoRho Mp L = rho := by
  sorry

/-- With L = 1/H the density is exactly Mp^2 H^2: today's H is the scale. -/
theorem holo_hubble_form (Mp H : ℝ) (hH : 0 < H) :
    holoRho Mp (1 / H) = Mp ^ 2 * H ^ 2 := by
  sorry

/-- The H-map is a bijection on positives: inputting H is observing rho. -/
theorem holo_bij (Mp : ℝ) (hMp : 0 < Mp) :
    Set.BijOn (fun H : ℝ => holoRho Mp (1 / H)) {x | 0 < x} {y | 0 < y} := by
  sorry

/-- Exact ratio under a relative change H -> H(1+e). -/
theorem holo_ratio (Mp H e : ℝ) (hMp : 0 < Mp) (hH : 0 < H) (he : -1 < e) :
    holoRho Mp (1 / (H * (1 + e))) / holoRho Mp (1 / H) = (1 + e) ^ 2 := by
  sorry

end ImaginedCosmos.Census.Holo
