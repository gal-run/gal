import Enforcement

/-!
# One set of principles: the formal part of question E005

Question E002 defined a mechanism and what it means for one to enforce a rule. Question E004 placed each kind of rule at
a point. A configuration holds many rules, each enforced at its own point, and some decided by a model rather than by a
program. This file proves what makes such a set one guarantee rather than many separate ones:

* **Gates stack.** Mechanisms that only let an action through, refuse it or halt the run, each keeping its own rule,
  keep every rule together when an action goes through only if all of them let it (`stack_keeps`,
  `stack_enforces`).
* **An edit must be judged after it is made.** If one mechanism rewrites an action that another judged only as it was
  proposed, the other's rule can break, although each mechanism alone enforces its own (`unvetted_edit_breaks_the_stack`).
  If the gate judges the action as rewritten, both rules hold (`edit_then_gate_keeps`).
* **A statistical part adds no guarantee.** With an advisor that lets everything through, a mechanism is the mechanism
  alone (`allowing_advisor_is_the_mechanism`, `advisor_adds_no_guarantee`). A rule that holds whatever the advisor
  decides holds without it (`guarantee_is_the_deterministic_part`). With question E002's `advisor_may_only_tighten`, the
  guarantee of a mechanism with an advisor is the guarantee of its deterministic part: never less, and no more.
-/

namespace Enforcement.Principles

open Enforcement

variable {Act Obs Obs₁ Obs₂ : Type}

/-- What a mechanism answers on a proposed action: its response where it controls the action, and `allow` where it
does not, since an action it does not control takes effect whatever it says. -/
def answer (M : Mechanism Act Obs) (run : List Act) (a : Act) : Response Act :=
  if M.controls a then M.decide (M.see run a) else .allow

theorem step_allow (M : Mechanism Act Obs) {run : List Act} {a : Act} (h : answer M run a = .allow) :
    step M run a = some (run ++ [a]) := by
  unfold answer at h
  by_cases hc : M.controls a = true <;> simp_all [step]

theorem step_edit (M : Mechanism Act Obs) {run : List Act} {a b : Act} (h : answer M run a = .edit b) :
    step M run a = some (run ++ [b]) := by
  unfold answer at h
  by_cases hc : M.controls a = true <;> simp_all [step]

/-- A gate answers `allow`, `suppress` or `halt`, and where it answers `allow` the action takes effect. -/
theorem gate_answer (M : Mechanism Act Obs) (hg : Gate M) (run : List Act) (a : Act) :
    (answer M run a = .allow ∧ step M run a = some (run ++ [a])) ∨ answer M run a = .suppress ∨
      answer M run a = .halt := by
  rcases hA : answer M run a with _ | _ | b | bs | _
  · exact Or.inl ⟨rfl, step_allow M hA⟩
  · exact Or.inr (Or.inl rfl)
  · unfold answer at hA
    by_cases hc : M.controls a = true
    · rcases hg (M.see run a) with h | h | h <;> simp_all
    · simp_all
  · unfold answer at hA
    by_cases hc : M.controls a = true
    · rcases hg (M.see run a) with h | h | h <;> simp_all
    · simp_all
  · exact Or.inr (Or.inr rfl)

/-! ## 1. Gates stack -/

/-- Two mechanisms at one point: the action goes through only if both let it, and a refusal by either wins
(question E002's `tighten`, with the second mechanism in the advisor's place). -/
def stack (M₁ : Mechanism Act Obs₁) (M₂ : Mechanism Act Obs₂) : Mechanism Act (List Act × Act) :=
  { see := fun run a => (run, a), controls := fun _ => true,
    decide := fun o => tighten (answer M₁ o.1 o.2) (answer M₂ o.1 o.2) }

/-- Two gates, each keeping its own rule, keep both rules when stacked. -/
theorem stack_keeps (M₁ : Mechanism Act Obs₁) (M₂ : Mechanism Act Obs₂) (R₁ R₂ : Rule Act) (hg₁ : Gate M₁)
    (hg₂ : Gate M₂) (hK₁ : Keeps M₁ R₁) (hK₂ : Keeps M₂ R₂) : Keeps (stack M₁ M₂) (fun t => R₁ t ∧ R₂ t) := by
  rintro run a run' ⟨h₁, h₂⟩ hs
  rcases gate_answer M₁ hg₁ run a with ⟨e₁, s₁⟩ | e₁ | e₁ <;>
    rcases gate_answer M₂ hg₂ run a with ⟨e₂, s₂⟩ | e₂ | e₂ <;>
    simp [step, stack, tighten, e₁, e₂] at hs <;> subst hs
  · exact ⟨hK₁ run a _ h₁ s₁, hK₂ run a _ h₂ s₂⟩
  all_goals exact ⟨h₁, h₂⟩

theorem stack_enforces (M₁ : Mechanism Act Obs₁) (M₂ : Mechanism Act Obs₂) (R₁ R₂ : Rule Act) (hg₁ : Gate M₁)
    (hg₂ : Gate M₂) (hK₁ : Keeps M₁ R₁) (hK₂ : Keeps M₂ R₂) (h₁ : R₁ []) (h₂ : R₂ []) :
    Enforces (stack M₁ M₂) (fun t => R₁ t ∧ R₂ t) :=
  keeps_enforces _ _ (stack_keeps M₁ M₂ R₁ R₂ hg₁ hg₂ hK₁ hK₂) ⟨h₁, h₂⟩

/-! ## 2. An edit must be judged after it is made -/

/-- A mechanism that rewrites every action into `false` enforces "no `true`"; a gate that refuses `false` enforces
"no `false`"; stacked, the gate judges `true` as proposed, lets it through, and the rewrite into `false` takes effect. -/
theorem unvetted_edit_breaks_the_stack :
    ∃ (M₁ M₂ : Mechanism Bool Bool) (R₁ R₂ : Rule Bool), Enforces M₁ R₁ ∧ Gate M₂ ∧ Enforces M₂ R₂ ∧
      ¬ Enforces (stack M₁ M₂) (fun t => R₁ t ∧ R₂ t) := by
  let M₁ : Mechanism Bool Bool := { see := fun _ a => a, controls := fun _ => true, decide := fun _ => .edit false }
  let M₂ : Mechanism Bool Bool :=
    { see := fun _ a => a, controls := fun _ => true, decide := fun a => if a then .allow else .suppress }
  refine ⟨M₁, M₂, fun t => true ∉ t, fun t => false ∉ t, ?_, ?_, ?_, ?_⟩
  · refine keeps_enforces _ _ (fun run a run' h hs => ?_) (by simp)
    simp [step, M₁] at hs
    subst hs
    simpa using h
  · intro o
    cases o <;> simp [M₂]
  · refine keeps_enforces _ _ (fun run a run' h hs => ?_) (by simp)
    cases a <;> simp [step, M₂] at hs <;> subst hs <;> simpa using h
  · intro hE
    have h := hE [true]
    simp [exec, step, stack, answer, tighten, M₁, M₂] at h

/-- A mechanism that may rewrite, followed by a gate that judges the action as rewritten. -/
def editThenGate (E : Mechanism Act Obs₁) (G : Mechanism Act Obs₂) : Mechanism Act (List Act × Act) :=
  { see := fun run a => (run, a), controls := fun _ => true,
    decide := fun o =>
      match answer E o.1 o.2 with
      | .allow => answer G o.1 o.2
      | .edit b =>
        match answer G o.1 b with
        | .allow => .edit b
        | r => r
      | r => r }

/-- If the gate judges what the rewrite produced, the rules of both hold. An insertion would add actions the gate has
not judged, so the rewriting mechanism inserts nothing. -/
theorem edit_then_gate_keeps (E : Mechanism Act Obs₁) (G : Mechanism Act Obs₂) (R₁ R₂ : Rule Act)
    (hi : ∀ run a bs, answer E run a ≠ .insert bs) (hg : Gate G) (hK₁ : Keeps E R₁) (hK₂ : Keeps G R₂) :
    Keeps (editThenGate E G) (fun t => R₁ t ∧ R₂ t) := by
  rintro run a run' ⟨h₁, h₂⟩ hs
  cases hE : answer E run a with
  | allow =>
    rcases gate_answer G hg run a with ⟨e, s⟩ | e | e <;> simp [step, editThenGate, hE, e] at hs
    · subst hs
      exact ⟨hK₁ run a _ h₁ (step_allow E hE), hK₂ run a _ h₂ s⟩
    · subst hs
      exact ⟨h₁, h₂⟩
  | suppress =>
    simp [step, editThenGate, hE] at hs
    subst hs
    exact ⟨h₁, h₂⟩
  | edit b =>
    rcases gate_answer G hg run b with ⟨e, s⟩ | e | e <;> simp [step, editThenGate, hE, e] at hs
    · subst hs
      exact ⟨hK₁ run a _ h₁ (step_edit E hE), hK₂ run b _ h₂ s⟩
    · subst hs
      exact ⟨h₁, h₂⟩
  | insert bs => exact absurd hE (hi run a bs)
  | halt => simp [step, editThenGate, hE] at hs

/-! ## 3. A statistical part adds no guarantee -/

theorem exec_congr {M : Mechanism Act Obs₁} {M' : Mechanism Act Obs₂} (h : ∀ run a, step M run a = step M' run a) :
    ∀ ps run, exec M run ps = exec M' run ps := by
  intro ps
  induction ps with
  | nil => intro run; simp [exec]
  | cons a ps ih =>
    intro run
    simp only [exec, h run a]
    cases step M' run a <;> simp [ih]

/-- An advisor that lets everything through leaves the mechanism as it is. -/
theorem allowing_advisor_is_the_mechanism (M : Mechanism Act Obs) (run : List Act) (a : Act) :
    step (withAdvisor M (fun _ _ => .allow)) run a = step M run a := by
  by_cases hc : M.controls a = true <;> simp [step, withAdvisor, tighten, hc]

theorem advisor_adds_no_guarantee (M : Mechanism Act Obs) (R : Rule Act) :
    Enforces (withAdvisor M (fun _ _ => .allow)) R ↔ Enforces M R := by
  simp only [Enforces, exec_congr (allowing_advisor_is_the_mechanism M)]

/-- A rule that holds whatever the advisor decides holds without the advisor: the guarantee is the deterministic
part's. -/
theorem guarantee_is_the_deterministic_part (M : Mechanism Act Obs) (R : Rule Act)
    (h : ∀ adv, Enforces (withAdvisor M adv) R) : Enforces M R :=
  (advisor_adds_no_guarantee M R).1 (h _)

end Enforcement.Principles
