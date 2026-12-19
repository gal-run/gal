import SolutionEverpresentCone
import Mathlib.Probability.ConditionalExpectation
import Mathlib.Probability.Distributions.Gaussian.Real

import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
import Mathlib.MeasureTheory.Function.L2Space
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FunProp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Probability.Martingale.Convergence

namespace ImaginedCosmos.Census.EverpresentVolumeClock

open Filter Set MeasureTheory
open scoped Topology BigOperators MeasureTheory ENNReal NNReal

def partialAction (x : ℕ → ℝ) (n : ℕ) : ℝ :=
  ∑ i ∈ Finset.range n, x i


private theorem action_step (x : ℕ → ℝ) (n : ℕ) :
    partialAction x (n+1) = partialAction x n+x n := by
  unfold partialAction
  exact Finset.sum_range_succ x n

theorem reciprocal_variance_budget (V : ℕ → ℝ) (hincr : Monotone V)
    (hpos : ∀ i, 0<V i) (n : ℕ) :
    (∑ i ∈ Finset.range n, (V (i+1)-V i)/(V (i+1))^2) ≤ 1/V 0-1/V n := by
  have hPoint (i : ℕ) : (V (i+1)-V i)/(V (i+1))^2 ≤ 1/V i-1/V (i+1) := by
    have hOrder : V i≤V (i+1) := hincr (Nat.le_succ i)
    have hProd : 0<V i*V (i+1) := mul_pos (hpos i) (hpos (i+1))
    have hOrderProd : V i*V (i+1)≤(V (i+1))^2 := by
      rw [pow_two]
      exact mul_le_mul_of_nonneg_right hOrder (hpos (i+1)).le
    calc
      _ ≤ (V (i+1)-V i)/(V i*V (i+1)) :=
        div_le_div_of_nonneg_left (sub_nonneg.mpr hOrder) hProd hOrderProd
      _ = _ := by field_simp [(hpos i).ne',(hpos (i+1)).ne']
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have hBound := hPoint n
    linarith only [ih,hBound]

theorem normalized_summation_by_parts (V x : ℕ → ℝ) (hpos : ∀ i, 0<V i) (n : ℕ) :
    let M := partialAction (fun i => x i/V (i+1))
    partialAction x n = V n*M n -
      ∑ i ∈ Finset.range n, M i*(V (i+1)-V i) := by
  dsimp only
  let Y := fun i => x i/V (i+1)
  let M := partialAction Y
  change partialAction x n=V n*M n-∑ i ∈ Finset.range n, M i*(V (i+1)-V i)
  have hM (i : ℕ) : M (i+1)=M i+Y i := action_step Y i
  have hX (i : ℕ) : V (i+1)*Y i=x i := by
    unfold Y
    field_simp [(hpos (i+1)).ne']
  induction n with
  | zero => simp [M,partialAction]
  | succ n ih =>
    rw [action_step x n,hM n,Finset.sum_range_succ,ih]
    nlinarith only [hX n]

theorem weighted_volume_mean (V f : ℕ → ℝ) (L : ℝ)
    (hincr : Monotone V) (hpos : ∀ i, 0<V i)
    (hV : Tendsto V atTop atTop) (hF : Tendsto f atTop (𝓝 L)) :
    Tendsto (fun n => (∑ i ∈ Finset.range n, (f i-L)*(V (i+1)-V i))/V n)
      atTop (𝓝 0) := by
  let w := fun i => V (i+1)-V i
  let F := partialAction (fun i => |f i-L| * w i)
  have hw (i : ℕ) : 0≤w i := sub_nonneg.mpr (hincr (Nat.le_succ i))
  have hAbs (n : ℕ) : |(∑ i ∈ Finset.range n, (f i-L)*w i)|≤F n := by
    induction n with
    | zero => simp [F,partialAction]
    | succ n ih =>
      rw [Finset.sum_range_succ,show F (n+1)=F n+|f n-L| * w n from action_step _ n]
      refine (abs_add_le _ _).trans ?_
      rw [abs_mul,abs_of_nonneg (hw n)]
      linarith only [ih]
  apply Metric.tendsto_nhds.2
  intro ε hε
  have hSmall : ∀ᶠ k in atTop, |f k-L|<ε/2 := by
    have hNear : ∀ᶠ k in atTop, f k∈Metric.ball L (ε/2) :=
      hF (Metric.ball_mem_nhds L (by positivity))
    filter_upwards [hNear] with k hk
    simpa only [Metric.mem_ball,Real.dist_eq] using hk
  obtain ⟨N,hTail⟩ := eventually_atTop.1 hSmall
  let C := F N
  have hBound (n : ℕ) (hn : N≤n) : F n≤C+(ε/2)*(V n - V N) := by
    induction n, hn using Nat.le_induction with
    | base => simp [C]
    | succ n hn ih =>
      rw [show F (n+1)=F n+|f n-L| * w n from action_step _ n]
      have hStep := mul_le_mul_of_nonneg_right (hTail n hn).le (hw n)
      dsimp only [w] at hStep ⊢
      linarith only [hStep,ih]
  filter_upwards [eventually_ge_atTop N,hV.eventually (eventually_gt_atTop (C/(ε/2)))]
    with n hn hLarge
  rw [Real.dist_eq,sub_zero,abs_div,abs_of_pos (hpos n)]
  have hSize : C/V n<ε/2 := by
    have hProd := (div_lt_iff₀ (by positivity : 0<ε/2)).1 hLarge
    exact (div_lt_iff₀ (hpos n)).2 (by linarith only [hProd])
  have hDrop : F n ≤ C+(ε/2)*V n := by
    have hLess := mul_le_mul_of_nonneg_left (sub_le_self (V n) (hpos N).le)
      (by positivity : 0≤ε/2)
    linarith only [hBound n hn,hLess]
  calc
    _ ≤ F n/V n := div_le_div_of_nonneg_right (hAbs n) (hpos n).le
    _ ≤ (C+(ε/2)*V n)/V n := div_le_div_of_nonneg_right hDrop (hpos n).le
    _ = C/V n+ε/2 := by field_simp [(hpos n).ne']
    _ < ε := by linarith only [hSize]

theorem volume_clock_kronecker (V x : ℕ → ℝ) (L : ℝ)
    (hincr : Monotone V) (hpos : ∀ i, 0<V i)
    (hV : Tendsto V atTop atTop)
    (hM : Tendsto (partialAction (fun i => x i/V (i+1))) atTop (𝓝 L)) :
    Tendsto (fun n => partialAction x n/V n) atTop (𝓝 0) := by
  let M := partialAction (fun i => x i/V (i+1))
  let w := fun i => V (i+1)-V i
  let E := fun n => (∑ i ∈ Finset.range n, (M i-L)*w i)/V n
  have hWeightSum (n : ℕ) : (∑ i ∈ Finset.range n,w i)=V n-V 0 := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Finset.sum_range_succ,ih]
      dsimp only [w]
      ring
  have hSplit (n : ℕ) : (∑ i ∈ Finset.range n,M i*w i)=
      (∑ i ∈ Finset.range n,(M i-L)*w i)+L*(V n-V 0) := by
    rw [←hWeightSum,Finset.mul_sum,←Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    ring
  have hFormula (n : ℕ) : partialAction x n/V n = (M n-L)+(L*V 0)/V n-E n := by
    have h := normalized_summation_by_parts V x hpos n
    change partialAction x n=V n*M n-∑ i ∈ Finset.range n,M i*w i at h
    rw [h,hSplit]
    unfold E
    field_simp [(hpos n).ne']
    ring
  have hE : Tendsto E atTop (𝓝 0) := weighted_volume_mean V M L hincr hpos hV hM
  have hL : Tendsto (fun _ : ℕ => L) atTop (𝓝 L) := tendsto_const_nhds
  have hDiff : Tendsto (fun n=>M n-L) atTop (𝓝 0) := by simpa using hM.sub hL
  have hConst : Tendsto (fun _ : ℕ => L*V 0) atTop (𝓝 (L*V 0)) := tendsto_const_nhds
  have hRatio : Tendsto (fun n => (L*V 0)/V n) atTop (𝓝 0) := by
    simpa only [Function.comp_def,div_eq_mul_inv,mul_zero] using hConst.mul (tendsto_inv_atTop_zero.comp hV)
  have hCombined : Tendsto (fun n => (M n-L)+(L*V 0)/V n-E n) atTop (𝓝 0) := by
    simpa using (hDiff.add hRatio).sub hE
  exact hCombined.congr' (Filter.Eventually.of_forall (fun n => (hFormula n).symm))

theorem martingale_volume_clock_decay {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsFiniteMeasure μ] (F : Filtration ℕ m)
    (V x : Ω → ℕ → ℝ) (B : ℝ≥0)
    (hVolume : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ ∀ i, 0<V ω i)
    (hMartingale : Martingale
      (fun n ω => partialAction (fun i => x ω i/V ω (i+1)) n) F μ)
    (hBound : ∀ n, eLpNorm (fun ω => partialAction (fun i => x ω i/V ω (i+1)) n) 1 μ ≤ B) :
    ∀ᵐ ω ∂μ, Tendsto (V ω) atTop atTop →
      Tendsto (fun n => partialAction (x ω) n/V ω n) atTop (𝓝 0) := by
  let M := fun n ω => partialAction (fun i => x ω i/V ω (i+1)) n
  have hUniform : (⨆ n, eLpNorm (M n) 1 μ) < ∞ :=
    (iSup_le hBound).trans_lt ENNReal.coe_lt_top
  have hConv := hMartingale.submartingale.exists_ae_tendsto_of_bdd hUniform
  filter_upwards [hVolume,hConv] with ω hV hM
  intro hDiverges
  obtain ⟨hMono,hPos⟩ := hV
  obtain ⟨L,hLimit⟩ := hM
  exact volume_clock_kronecker (V ω) (x ω) L hMono hPos hDiverges hLimit

section

variable {Ω : Type*} [m : MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

theorem centered_increment_energy (G : MeasurableSpace Ω) (hG : G ≤ m)
    (M Y : Ω → ℝ) (hM : StronglyMeasurable[G] M) (hMlp : MemLp M 2 μ)
    (hYlp : MemLp Y 2 μ) (hMean : μ[Y | G] =ᵐ[μ] 0) :
    (∫ ω, (M ω + Y ω)^2 ∂μ) = (∫ ω, (M ω)^2 ∂μ) + ∫ ω, (Y ω)^2 ∂μ := by
  have hCross : Integrable (M * Y) μ := hMlp.integrable_mul hYlp
  have hYint : Integrable Y μ := hYlp.integrable (by norm_num)
  have hPull := condExp_mul_of_stronglyMeasurable_left (μ := μ) hM hCross hYint
  have hZero : μ[M * Y | G] =ᵐ[μ] 0 := by
    filter_upwards [hPull,hMean] with ω hP hZ
    simp only [Pi.mul_apply, Pi.zero_apply] at hP hZ ⊢
    rw [hP,hZ,mul_zero]
  have hCrossZero : (∫ ω, M ω * Y ω ∂μ)=0 := by
    calc
      _ = ∫ ω, (μ[M * Y | G]) ω ∂μ := (integral_condExp hG).symm
      _ = _ := by simpa using integral_congr_ae hZero
  have hExpand : (fun ω => (M ω + Y ω)^2) =
      (fun ω => (M ω)^2 + (Y ω)^2 + 2 * (M ω * Y ω)) := by
    funext ω
    ring
  rw [hExpand]
  change (∫ ω, ((fun ω => (M ω)^2) + (fun ω => (Y ω)^2)) ω + 2 * (M * Y) ω ∂μ) = _
  rw [integral_add (hMlp.integrable_sq.add hYlp.integrable_sq) (hCross.const_mul 2)]
  simp only [Pi.add_apply,Pi.mul_apply]
  rw [integral_add hMlp.integrable_sq hYlp.integrable_sq,
    integral_const_mul,hCrossZero,mul_zero,add_zero]

theorem predictable_innovation_moments (G : MeasurableSpace Ω) (hG : G ≤ m)
    (c ξ : Ω → ℝ) (C : ℝ≥0) (hc : StronglyMeasurable[G] c)
    (hξ : MemLp ξ 2 μ) (hBound : ∀ᵐ ω ∂μ, ‖c ω‖ ≤ C)
    (hMean : μ[ξ | G] =ᵐ[μ] 0) (hSecond : μ[(fun ω => (ξ ω)^2) | G] =ᵐ[μ] 1) :
    MemLp (c * ξ) 2 μ ∧ μ[c * ξ | G] =ᵐ[μ] 0 ∧
      (∫ ω, (c ω * ξ ω)^2 ∂μ) = ∫ ω, (c ω)^2 ∂μ := by
  let _ : MeasurableSpace Ω := m
  have hMeas : @AEStronglyMeasurable Ω ℝ _ m m c μ := (hc.mono hG).aestronglyMeasurable
  have hCBdd : MemLp c ∞ μ := memLp_top_of_bound hMeas C hBound
  have hL2 : MemLp (c * ξ) 2 μ := hCBdd.mul hξ
  have hL1 : Integrable (c * ξ) μ := hL2.integrable (by norm_num)
  have hξL1 : Integrable ξ μ := hξ.integrable (by norm_num)
  refine ⟨hL2,?_,?_⟩
  · have hPull := condExp_mul_of_stronglyMeasurable_left (μ := μ) hc hL1 hξL1
    filter_upwards [hPull,hMean] with ω hP hZ
    simp only [Pi.mul_apply, Pi.zero_apply] at hP hZ ⊢
    rw [hP,hZ,mul_zero]
  · have hSq : (fun ω => (c ω * ξ ω)^2) = c^2 * (fun ω => (ξ ω)^2) := by
      funext ω
      exact mul_pow (c ω) (ξ ω) 2
    have hInt : Integrable (c^2 * (fun ω => (ξ ω)^2)) μ := by
      rw [← hSq]
      exact hL2.integrable_sq
    have hPull := condExp_mul_of_stronglyMeasurable_left (μ := μ) (hc.pow 2) hInt hξ.integrable_sq
    have hCond : μ[(fun ω => (c ω * ξ ω)^2) | G] =ᵐ[μ] fun ω => (c ω)^2 := by
      rw [hSq]
      filter_upwards [hPull,hSecond] with ω hP hZ
      simp only [Pi.mul_apply, Pi.one_apply] at hP hZ ⊢
      rw [hP,hZ,mul_one]
      rfl
    calc
      _ = ∫ ω, (μ[(fun ω => (c ω * ξ ω)^2) | G]) ω ∂μ := (integral_condExp hG).symm
      _ = _ := integral_congr_ae hCond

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
  let Y := fun n => c n * ξ n
  let M := fun (n : ℕ) (ω : Ω) => ∑ i ∈ Finset.range n, Y i ω
  change Martingale M F μ ∧ ∀ n, eLpNorm (M n) 1 μ ≤ ↑(1+K)
  have hMom (n : ℕ) :=
    predictable_innovation_moments (F n) (F.le n) (c n) (ξ n) C (hc n)
      (hξL2 n) (hBound n) (hMean n) (hSecond n)
  have hZero : M 0 = 0 := by ext ω; simp [M]
  have hStep (n : ℕ) : M (n+1) = M n + Y n := by
    ext ω
    exact Finset.sum_range_succ (fun i => Y i ω) n
  have hAdapt : StronglyAdapted F M := by
    intro n
    induction n with
    | zero => rw [hZero]; exact stronglyMeasurable_const
    | succ n ih =>
      rw [hStep]
      exact ((ih.mono (F.mono (Nat.le_succ n))).add
        (((hc n).mono (F.mono (Nat.le_succ n))).mul (hξ n)))
  have hLp (n : ℕ) : MemLp (M n) 2 μ := by
    induction n with
    | zero => rw [hZero]; exact MemLp.zero
    | succ n ih => rw [hStep]; exact ih.add (hMom n).1
  have hInt (n : ℕ) : Integrable (M n) μ := (hLp n).integrable (by norm_num)
  constructor
  · apply martingale_nat hAdapt hInt
    intro n
    rw [hStep]
    have hAdd := condExp_add (hInt n) ((hMom n).1.integrable (by norm_num)) (F n)
    have hCond := condExp_of_stronglyMeasurable (F.le n) (hAdapt n) (hInt n)
    filter_upwards [hAdd,(hMom n).2.1] with ω hA hB
    simp only [Pi.add_apply,Pi.zero_apply] at hA hB ⊢
    rw [hA,hCond,hB,add_zero]
  · intro n
    have hCInt (i : ℕ) : Integrable (fun ω => (c i ω)^2) μ := by
      refine (integrable_const ((C:ℝ)^2)).mono'
        (((hc i).mono (F.le i)).pow 2).aestronglyMeasurable ?_
      filter_upwards [hBound i] with ω hB
      rw [Real.norm_eq_abs,abs_of_nonneg (sq_nonneg _)]
      have ha : |c i ω| ≤ (C:ℝ) := by simpa only [Real.norm_eq_abs] using hB
      have hs : |c i ω| ^ 2 ≤ (C:ℝ)^2 := pow_le_pow_left₀ (abs_nonneg _) ha 2
      rwa [sq_abs] at hs
    have hE (k : ℕ) : (∫ ω, (M k ω)^2 ∂μ) =
        ∑ i ∈ Finset.range k, ∫ ω, (c i ω)^2 ∂μ := by
      induction k with
      | zero => simp [hZero]
      | succ k ih =>
        have hRec := centered_increment_energy (F k) (F.le k) (M k) (Y k) (hAdapt k)
          (hLp k) (hMom k).1 (hMom k).2.1
        rw [hStep,Finset.sum_range_succ]
        change (∫ ω, (M k ω+Y k ω)^2 ∂μ) = _
        rw [hRec,ih]
        have hm := (hMom k).2.2
        change (∫ ω, (Y k ω)^2 ∂μ) = _ at hm
        rw [hm]
    have hSumInt : Integrable (fun ω => ∑ i ∈ Finset.range n, (c i ω)^2) μ := by
      exact integrable_finsetSum _ (fun i _ => hCInt i)
    have hIntegral : (∫ ω, (M n ω)^2 ∂μ) ≤ K := by
      rw [hE, ← integral_finsetSum _ (fun i _ => hCInt i)]
      have hComparison := integral_mono_ae hSumInt (integrable_const (K:ℝ)) (hBudget n)
      simpa using hComparison
    have hNorm : (∫ ω, ‖M n ω‖ ∂μ) ≤ 1+(K:ℝ) := by
      have hComparison := integral_mono (hInt n).norm
        ((integrable_const (1:ℝ)).add (hLp n).integrable_sq) (fun ω => by
          change ‖M n ω‖ ≤ 1+(M n ω)^2
          rw [Real.norm_eq_abs,abs_le]
          constructor <;> nlinarith [sq_nonneg (M n ω-1),sq_nonneg (M n ω+1)])
      simp only [Pi.add_apply] at hComparison
      rw [integral_add (integrable_const (1:ℝ)) (hLp n).integrable_sq] at hComparison
      have hOne : (∫ _ : Ω, (1:ℝ) ∂μ)=1 := by simp
      rw [hOne] at hComparison
      linarith only [hComparison,hIntegral]
    rw [eLpNorm_one_eq_lintegral_eNorm (hInt n).aestronglyMeasurable,
      ← ofReal_integral_norm_eq_lintegral_eNorm (hInt n)]
    have hEq : 1+(K:ℝ) = ((1+K:ℝ≥0):ℝ) := by simp
    rw [hEq] at hNorm
    simpa only [ENNReal.ofReal_coe_nnreal] using ENNReal.ofReal_le_ofReal hNorm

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
  let K : ℝ≥0 := ⟨σ^2/v,div_nonneg (sq_nonneg σ) hv.le⟩
  let C : ℝ≥0 := ⟨Real.sqrt K,Real.sqrt_nonneg _⟩
  let c := predictableVolumeCoeff V σ
  have hPos : ∀ᵐ ω ∂μ, Monotone (V ω) ∧ ∀ n, 0<V ω n := by
    filter_upwards [hVolume] with ω hω
    exact ⟨hω.1,fun n => hv.trans_le (hω.2.trans (hω.1 (Nat.zero_le n)))⟩
  have hCoeff : StronglyAdapted F c := by
    intro n
    exact (stronglyMeasurable_const.mul (Real.continuous_sqrt.comp_stronglyMeasurable
      ((hPredict n).sub (hPast n)))).div (hPredict n)
  have hBudget (n : ℕ) : ∀ᵐ ω ∂μ, (∑ i ∈ Finset.range n, (c i ω)^2) ≤ K := by
    filter_upwards [hVolume,hPos] with ω hω hPosω
    have heq (i : ℕ) : (c i ω)^2 = σ^2*((V ω (i+1)-V ω i)/(V ω (i+1))^2) := by
      unfold c predictableVolumeCoeff
      rw [div_pow,mul_pow,Real.sq_sqrt (sub_nonneg.mpr (hω.1 (Nat.le_succ i))),mul_div_assoc]
    simp_rw [heq,← Finset.mul_sum]
    have hb := reciprocal_variance_budget (V ω) hPosω.1 hPosω.2 n
    have hBase : 1/V ω 0 ≤ 1/v := one_div_le_one_div_of_le hv hω.2
    have hEnd : 0≤1/V ω n := one_div_nonneg.mpr (hPosω.2 n).le
    calc
      _ ≤ σ^2 * (1/V ω 0-1/V ω n) := mul_le_mul_of_nonneg_left hb (sq_nonneg σ)
      _ ≤ σ^2 * (1/v) := mul_le_mul_of_nonneg_left (by linarith only [hBase,hEnd]) (sq_nonneg σ)
      _ = _ := by change σ^2*(1/v)=σ^2/v; ring
  have hBdd (n : ℕ) : ∀ᵐ ω ∂μ, ‖c n ω‖ ≤ C := by
    filter_upwards [hBudget (n+1)] with ω hB
    have hm : n ∈ Finset.range (n+1) := Finset.mem_range.2 (Nat.lt_succ_self n)
    have hv : (c n ω)^2 ≤ K :=
      (Finset.single_le_sum (fun i _ => sq_nonneg (c i ω)) hm).trans hB
    change ‖c n ω‖ ≤ Real.sqrt K
    rw [Real.norm_eq_abs]
    exact Real.le_sqrt (abs_nonneg _) (by positivity) |>.2 (by simpa using hv)
  obtain ⟨hMart,hNorm⟩ := predictable_innovation_martingale F c ξ C K hCoeff hξ hξL2 hBdd hMean hSecond hBudget
  let x := fun (ω : Ω) i => σ * Real.sqrt (V ω (i+1)-V ω i) * ξ i ω
  have hM : (fun n ω => partialAction (fun i => x ω i/V ω (i+1)) n) =
      fun n ω => ∑ i ∈ Finset.range n, c i ω * ξ i ω := by
    funext n ω
    apply Finset.sum_congr rfl
    intro i _
    unfold c x predictableVolumeCoeff
    ring
  have hDecay := martingale_volume_clock_decay μ F V x (1+K) hPos (by rw [hM]; exact hMart) (fun n => by
    rw [congrFun hM n]
    exact hNorm n)
  filter_upwards [hDecay] with ω hω
  intro hDiv
  have hInit : Tendsto (fun n => S0 ω/V ω n) atTop (𝓝 0) := by
    simpa only [Function.comp_def,div_eq_mul_inv,mul_zero] using
      (tendsto_const_nhds (x := S0 ω)).mul (tendsto_inv_atTop_zero.comp hDiv)
  simpa only [x,partialAction,add_div,add_zero] using hInit.add (hω hDiv)

section

open ProbabilityTheory
open scoped ProbabilityTheory

theorem independent_standard_gaussian_moments {Ω : Type*} [m : MeasurableSpace Ω]
    (μ : Measure Ω) [IsProbabilityMeasure μ] (G : MeasurableSpace Ω) (hG : G ≤ m)
    (ξ : Ω → ℝ) (hξ : @Measurable Ω ℝ m _ ξ)
    (hLaw : @Measure.map Ω ℝ m inferInstance ξ μ = gaussianReal 0 1)
    (hIndep : Indep (MeasurableSpace.comap ξ inferInstance) G μ) :
    MemLp ξ 2 μ ∧ μ[ξ | G] =ᵐ[μ] 0 ∧ μ[(fun ω => (ξ ω)^2) | G] =ᵐ[μ] 1 := by
  let _ : MeasurableSpace Ω := m
  have hIdent : @IdentDistrib Ω ℝ ℝ m _ _ ξ id μ (gaussianReal 0 1) :=
    ⟨hξ.aemeasurable,measurable_id.aemeasurable,by simpa using hLaw⟩
  have hξL2 : MemLp ξ 2 μ := hIdent.symm.memLp_snd (memLp_id_gaussianReal (μ := 0) (v := 1) 2)
  have hMeanInt : (∫ ω, ξ ω ∂μ)=0 := by
    simpa only [id_eq,integral_id_gaussianReal] using hIdent.integral_eq
  have hSecondInt : (∫ ω, (ξ ω)^2 ∂μ)=1 := by
    calc
      _ = ∫ x, x^2 ∂(@Measure.map Ω ℝ m inferInstance ξ μ) :=
        (integral_map (f := fun x : ℝ => x^2) hξ.aemeasurable (by fun_prop)).symm
      _ = 1 := by
        rw [hLaw]
        have hv := variance_fun_id_gaussianReal (μ := 0) (v := 1)
        rw [variance_eq_integral measurable_id'.aemeasurable] at hv
        simpa using hv
  let I : MeasurableSpace Ω := MeasurableSpace.comap ξ inferInstance
  have hI : I ≤ m := measurable_iff_comap_le.mp hξ
  have hXiI : @Measurable Ω ℝ I inferInstance ξ := measurable_iff_comap_le.mpr le_rfl
  refine ⟨hξL2,?_,?_⟩
  · have h := condExp_indep_eq hI hG hXiI.stronglyMeasurable hIndep
    filter_upwards [h] with ω hω
    exact hω.trans hMeanInt
  · change μ[(ξ^2 : Ω → ℝ) | G] =ᵐ[μ] 1
    have h := condExp_indep_eq hI hG (hXiI.stronglyMeasurable.pow 2) hIndep
    filter_upwards [h] with ω hω
    exact hω.trans hSecondInt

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
  have hMom n := independent_standard_gaussian_moments μ (F n) (F.le n) (ξ n)
    ((hξ n).mono (F.le (n+1))).measurable (hLaw n) (hIndep n)
  exact predictable_volume_recursion_decay μ F V ξ S0 σ v hv hVolume hPast hPredict hξ
    (fun n => (hMom n).1) (fun n => (hMom n).2.1) (fun n => (hMom n).2.2)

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
  have hDecay := predictable_volume_gaussian_decay μ F V ξ S0 σ v hv hVolume
    hPast hPredict hξ hLaw hIndep
  filter_upwards [hDecay] with ω hDecayω
  intro h hh hCont hPos hDiff hH hOrdinary hTime hV hF
  have hCone := asymptotic_hubble_implies_unbounded_cone (a ω) t0 T h hCont hPos hT hh hDiff hH
  have hVeq : (coneVolume (a ω) t0 ∘ time ω) =ᶠ[atTop] V ω := by
    filter_upwards [hV] with n hn using hn.symm
  have hDiverge : Tendsto (V ω) atTop atTop := (hCone.comp hTime).congr' hVeq
  have hΛ := (hDecayω hDiverge).const_mul κ
  rw [mul_zero] at hΛ
  have hRight := (hOrdinary.comp hTime).add hΛ
  rw [add_zero] at hRight
  have hLeft : Tendsto (fun n => A*(deriv (a ω) (time ω n)/a ω (time ω n))^2)
      atTop (𝓝 (A*h^2)) := (hH.comp hTime).pow 2 |>.const_mul A
  have hRight' : Tendsto (fun n => A*(deriv (a ω) (time ω n)/a ω (time ω n))^2) atTop (𝓝 0) := by
    apply hRight.congr'
    filter_upwards [hF] with n hn using hn.symm
  exact (by positivity : 0<A*h^2).ne' (tendsto_nhds_unique hLeft hRight')

end

end ImaginedCosmos.Census.EverpresentVolumeClock
