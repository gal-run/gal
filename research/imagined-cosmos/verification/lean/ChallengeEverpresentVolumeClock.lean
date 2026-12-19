import SolutionEverpresentCone
import Mathlib.Probability.ConditionalExpectation
import Mathlib.Probability.Distributions.Gaussian.Real

import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
import Mathlib.MeasureTheory.Function.L2Space
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Probability.Martingale.Convergence

namespace ImaginedCosmos.Census.EverpresentVolumeClock

open Filter Set MeasureTheory
open scoped Topology BigOperators MeasureTheory ENNReal NNReal

def partialAction (x : ℕ → ℝ) (n : ℕ) : ℝ :=
  ∑ i ∈ Finset.range n, x i


theorem reciprocal_variance_budget (V : ℕ → ℝ) (hincr : Monotone V)
    (hpos : ∀ i, 0<V i) (n : ℕ) :
    (∑ i ∈ Finset.range n, (V (i+1)-V i)/(V (i+1))^2) ≤ 1/V 0-1/V n := by
  sorry

theorem normalized_summation_by_parts (V x : ℕ → ℝ) (hpos : ∀ i, 0<V i) (n : ℕ) :
    let M := partialAction (fun i => x i/V (i+1))
    partialAction x n = V n*M n -
      ∑ i ∈ Finset.range n, M i*(V (i+1)-V i) := by
  sorry

theorem weighted_volume_mean (V f : ℕ → ℝ) (L : ℝ)
    (hincr : Monotone V) (hpos : ∀ i, 0<V i)
    (hV : Tendsto V atTop atTop) (hF : Tendsto f atTop (𝓝 L)) :
    Tendsto (fun n => (∑ i ∈ Finset.range n, (f i-L)*(V (i+1)-V i))/V n)
      atTop (𝓝 0) := by
  sorry

theorem volume_clock_kronecker (V x : ℕ → ℝ) (L : ℝ)
    (hincr : Monotone V) (hpos : ∀ i, 0<V i)
    (hV : Tendsto V atTop atTop)
    (hM : Tendsto (partialAction (fun i => x i/V (i+1))) atTop (𝓝 L)) :
    Tendsto (fun n => partialAction x n/V n) atTop (𝓝 0) := by
  sorry

theorem martingale_volume_clock_decay {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsFiniteMeasure μ] (F : Filtration ℕ m)
    (V x : Ω → ℕ → ℝ) (B : ℝ≥0)
    (hVolume : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ ∀ i, 0<V ω i)
    (hMartingale : Martingale
      (fun n ω => partialAction (fun i => x ω i/V ω (i+1)) n) F μ)
    (hBound : ∀ n, eLpNorm (fun ω => partialAction (fun i => x ω i/V ω (i+1)) n) 1 μ ≤ B) :
    ∀ᵐ ω ∂μ, Tendsto (V ω) atTop atTop →
      Tendsto (fun n => partialAction (x ω) n/V ω n) atTop (𝓝 0) := by
  sorry

section

variable {Ω : Type*} [m : MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

theorem centered_increment_energy (G : MeasurableSpace Ω) (hG : G ≤ m)
    (M Y : Ω → ℝ) (hM : StronglyMeasurable[G] M) (hMlp : MemLp M 2 μ)
    (hYlp : MemLp Y 2 μ) (hMean : μ[Y | G] =ᵐ[μ] 0) :
    (∫ ω, (M ω + Y ω)^2 ∂μ) = (∫ ω, (M ω)^2 ∂μ) + ∫ ω, (Y ω)^2 ∂μ := by
  sorry

theorem predictable_innovation_moments (G : MeasurableSpace Ω) (hG : G ≤ m)
    (c ξ : Ω → ℝ) (C : ℝ≥0) (hc : StronglyMeasurable[G] c)
    (hξ : MemLp ξ 2 μ) (hBound : ∀ᵐ ω ∂μ, ‖c ω‖ ≤ C)
    (hMean : μ[ξ | G] =ᵐ[μ] 0) (hSecond : μ[(fun ω => (ξ ω)^2) | G] =ᵐ[μ] 1) :
    MemLp (c * ξ) 2 μ ∧ μ[c * ξ | G] =ᵐ[μ] 0 ∧
      (∫ ω, (c ω * ξ ω)^2 ∂μ) = ∫ ω, (c ω)^2 ∂μ := by
  sorry

theorem predictable_innovation_martingale (F : Filtration ℕ m)
    (c ξ : ℕ → Ω → ℝ) (C K : ℝ≥0)
    (hc : StronglyAdapted F c)
    (hξ : ∀ n, StronglyMeasurable[F (n+1)] (ξ n))
    (hξL2 : ∀ n, MemLp (ξ n) 2 μ)
    (hBound : ∀ n, ∀ᵐ ω ∂μ, ‖c n ω‖ ≤ C)
    (hMean : ∀ n, μ[ξ n | F n] =ᵐ[μ] 0)
    (hSecond : ∀ n, μ[(fun ω => (ξ n ω)^2) | F n] =ᵐ[μ] 1)
    (hBudget : ∀ n, ∀ᵐ ω ∂μ, (∑ i ∈ Finset.range n, (c i ω)^2) ≤ K) :
    let M := fun (n : ℕ) (ω : Ω) => ∑ i ∈ Finset.range n, c i ω * ξ i ω
    Martingale M F μ ∧ ∀ n, eLpNorm (M n) 1 μ ≤ ↑(1+K) := by
  sorry

end
noncomputable def predictableVolumeCoeff {Ω : Type*} (V : Ω → ℕ → ℝ) (σ : ℝ)
    (n : ℕ) (ω : Ω) : ℝ :=
  σ * Real.sqrt (V ω (n+1) - V ω n) / V ω (n+1)

theorem predictable_volume_recursion_decay {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsProbabilityMeasure μ] (F : Filtration ℕ m)
    (V : Ω → ℕ → ℝ) (ξ : ℕ → Ω → ℝ) (S0 : Ω → ℝ) (σ v : ℝ) (hv : 0<v)
    (hVolume : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ v ≤ V ω 0)
    (hPast : ∀ n, StronglyMeasurable[F n] (fun ω => V ω n))
    (hPredict : ∀ n, StronglyMeasurable[F n] (fun ω => V ω (n+1)))
    (hξ : ∀ n, StronglyMeasurable[F (n+1)] (ξ n))
    (hξL2 : ∀ n, MemLp (ξ n) 2 μ)
    (hMean : ∀ n, μ[ξ n | F n] =ᵐ[μ] 0)
    (hSecond : ∀ n, μ[(fun ω => (ξ n ω)^2) | F n] =ᵐ[μ] 1) :
    ∀ᵐ ω ∂μ, Tendsto (V ω) atTop atTop →
      Tendsto (fun n => (S0 ω + ∑ i ∈ Finset.range n,
        σ * Real.sqrt (V ω (i+1)-V ω i) * ξ i ω) / V ω n) atTop (𝓝 0) := by
  sorry

section

open ProbabilityTheory
open scoped ProbabilityTheory

theorem independent_standard_gaussian_moments {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsProbabilityMeasure μ] (G : MeasurableSpace Ω) (hG : G ≤ m)
    (ξ : Ω → ℝ) (hξ : @Measurable Ω ℝ m _ ξ)
    (hLaw : @Measure.map Ω ℝ m inferInstance ξ μ = gaussianReal 0 1)
    (hIndep : Indep (MeasurableSpace.comap ξ inferInstance) G μ) :
    MemLp ξ 2 μ ∧ μ[ξ | G] =ᵐ[μ] 0 ∧ μ[(fun ω => (ξ ω)^2) | G] =ᵐ[μ] 1 := by
  sorry

theorem predictable_volume_gaussian_decay {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsProbabilityMeasure μ] (F : Filtration ℕ m)
    (V : Ω → ℕ → ℝ) (ξ : ℕ → Ω → ℝ) (S0 : Ω → ℝ) (σ v : ℝ) (hv : 0<v)
    (hVolume : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ v ≤ V ω 0)
    (hPast : ∀ n, StronglyMeasurable[F n] (fun ω => V ω n))
    (hPredict : ∀ n, StronglyMeasurable[F n] (fun ω => V ω (n+1)))
    (hξ : ∀ n, StronglyMeasurable[F (n+1)] (ξ n))
    (hLaw : ∀ n, μ.map (ξ n) = gaussianReal 0 1)
    (hIndep : ∀ n, Indep (MeasurableSpace.comap (ξ n) inferInstance) (F n) μ) :
    ∀ᵐ ω ∂μ, Tendsto (V ω) atTop atTop →
      Tendsto (fun n => (S0 ω + ∑ i ∈ Finset.range n,
        σ * Real.sqrt (V ω (i+1)-V ω i) * ξ i ω) / V ω n) atTop (𝓝 0) := by
  sorry

end

section

open ProbabilityTheory
open ImaginedCosmos.Census.EverpresentCone

theorem gaussian_volume_recursion_excludes_positive_hubble_limit {Ω : Type*}
    [m : MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ] (F : Filtration ℕ m)
    (V : Ω → ℕ → ℝ) (ξ : ℕ → Ω → ℝ) (S0 : Ω → ℝ) (σ v : ℝ) (hv : 0<v)
    (hVolume : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ v ≤ V ω 0)
    (hPast : ∀ n, StronglyMeasurable[F n] (fun ω => V ω n))
    (hPredict : ∀ n, StronglyMeasurable[F n] (fun ω => V ω (n+1)))
    (hξ : ∀ n, StronglyMeasurable[F (n+1)] (ξ n))
    (hLaw : ∀ n, μ.map (ξ n) = gaussianReal 0 1)
    (hIndep : ∀ n, Indep (MeasurableSpace.comap (ξ n) inferInstance) (F n) μ)
    (a ordinary : Ω → ℝ → ℝ) (time : Ω → ℕ → ℝ) (A κ t0 T : ℝ)
    (hA : 0<A) (hT : t0≤T) :
    ∀ᵐ ω ∂μ, ∀ h>0, Continuous (a ω) → (∀ t, 0<a ω t) →
      (∀ t≥T, DifferentiableAt ℝ (a ω) t) →
      Tendsto (fun t => deriv (a ω) t/a ω t) atTop (𝓝 h) →
      Tendsto (ordinary ω) atTop (𝓝 0) → Tendsto (time ω) atTop atTop →
      (∀ᶠ n in atTop, V ω n = coneVolume (a ω) t0 (time ω n)) →
      (∀ᶠ n in atTop, A*(deriv (a ω) (time ω n)/a ω (time ω n))^2 =
        ordinary ω (time ω n)+κ*((S0 ω + ∑ i ∈ Finset.range n,
          σ * Real.sqrt (V ω (i+1)-V ω i) * ξ i ω) / V ω n)) → False := by
  sorry

end

end ImaginedCosmos.Census.EverpresentVolumeClock
