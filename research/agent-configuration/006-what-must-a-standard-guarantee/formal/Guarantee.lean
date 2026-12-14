/-
Question 006, formal model: what a harness must do for a control to keep its guarantee, and what a rule must observe
to decide exactly on an effect.

Stated with Mathlib's finite sets and checked by Lean 4. Lean checks the deductions. The premises are the definitions
below; which agents consult which actions, and what their rules observe, are measurements (M11), not theorems.

A guarantee is about effects: a file read or written, a host reached, a program run. A harness decides on actions: a
tool call, a shell command. Between the two stand four parts of the harness, the four requirements of question 004
(section 4) and 005: the events at which it asks its controls, the vocabulary in which a rule says which actions it
applies to, the protocol by which the decision is carried out, and the law that combines the decisions of several
rules. Section 1 proves that the four together carry a control's guarantee into any harness; section 2 that none of
them follows from the other three; section 3 that a rule can be both sound and precise about an effect only if what
it observes of an action determines that effect.
-/
module

public import Mathlib.Data.Finset.Lattice.Fold
public import Mathlib.Order.Fin.Basic
public import Mathlib.Order.Monotone.Basic

@[expose] public section

namespace Guarantee

/-- How strict a decision on an action is: allow < ask < deny (question 003, after Claude Code's three rule lists). -/
abbrev Decision := Fin 3

def allow : Decision := 0
def ask : Decision := 1
def deny : Decision := 2

/-- A harness, as a control sees it. `Act` is what the agent does (a tool call, a shell command), `Eff` what an action
does to the world, `Rule` the items controls are written in. -/
structure Harness (Act Eff Rule : Type*) where
  /-- what an action does: the files it reads or writes, the hosts it reaches, the programs it runs -/
  effect : Act → Eff → Prop
  /-- the events: whether the harness asks its controls before this action -/
  consulted : Act → Bool
  /-- the vocabulary: whether a rule applies to an action -/
  applies : Rule → Act → Bool
  /-- the decision protocol: what the harness does with the decision its controls return -/
  enforce : Decision → Decision
  /-- the law: the decision of the rules that apply, combined -/
  law : Finset Rule → Decision

variable {Act Eff Rule O : Type*}

/-- An action is in the scope of a guarantee on the effects X when it has one of them. -/
def Reaches (H : Harness Act Eff Rule) (X : Eff → Prop) (a : Act) : Prop :=
  ∃ e, H.effect a e ∧ X e

/-- What happens to action a in configuration C: where the harness asks its controls, the enforced combination of the
rules of C that apply to a; where it does not, the action proceeds. -/
def outcome (H : Harness Act Eff Rule) (C : Finset Rule) (a : Act) : Decision :=
  if H.consulted a then H.enforce (H.law (C.filter (fun r => H.applies r a = true))) else allow

/-- Rules R guarantee decision d on the effects X when every action that has one of them is decided d or stricter in
every configuration that contains R: whatever the user, the project, a plugin or an administrator adds. -/
def Guarantees (H : Harness Act Eff Rule) (R : Finset Rule) (X : Eff → Prop) (d : Decision) : Prop :=
  ∀ C, R ⊆ C → ∀ a, Reaches H X a → d ≤ outcome H C a

/-! ## 1. The four requirements, and that together they suffice -/

/-- Events: the harness asks its controls before every action that has an effect in X. -/
def Mediates (H : Harness Act Eff Rule) (X : Eff → Prop) : Prop :=
  ∀ a, Reaches H X a → H.consulted a = true

/-- Vocabulary: some rule of R applies to every action that has an effect in X. -/
def Covers (H : Harness Act Eff Rule) (R : Finset Rule) (X : Eff → Prop) : Prop :=
  ∀ a, Reaches H X a → ∃ r ∈ R, H.applies r a = true

/-- Decision protocol: a decision of d or stricter is carried out as d or stricter. -/
def Carries (H : Harness Act Eff Rule) (d : Decision) : Prop :=
  ∀ x, d ≤ x → d ≤ H.enforce x

/-- What the control itself says: each of its rules, alone, decides d or stricter. -/
def Decides (H : Harness Act Eff Rule) (R : Finset Rule) (d : Decision) : Prop :=
  ∀ r ∈ R, d ≤ H.law {r}

/-- With mediation, coverage, a protocol that carries the decision and a monotone law (question 004), a control's
guarantee holds in the harness, whatever else is added. -/
theorem four_suffice {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop} {d : Decision}
    (hE : Mediates H X) (hV : Covers H R X) (hD : Carries H d) (hL : Monotone H.law) (hR : Decides H R d) :
    Guarantees H R X d := by
  intro C hRC a ha
  obtain ⟨r, hr, hra⟩ := hV a ha
  have hsub : ({r} : Finset Rule) ⊆ C.filter (fun r => H.applies r a = true) :=
    Finset.singleton_subset_iff.2 (Finset.mem_filter.2 ⟨hRC hr, hra⟩)
  rw [outcome, ite_eq_left (hE a ha)]
  exact hD _ ((hR r hr).trans (hL hsub))

/-- Mediation is also necessary: a guarantee stricter than allow holds only where the harness asks its controls
before every action in scope. -/
theorem guarantee_needs_mediation {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop} {d : Decision}
    (hd : allow < d) (h : Guarantees H R X d) : Mediates H X := by
  intro a ha
  by_contra hc
  have hle := h R (Finset.Subset.refl R) a ha
  rw [outcome, ite_eq_right hc] at hle
  exact absurd hle (not_le.2 hd)

/-! ## 2. None of the four follows from the other three -/

/-- A harness with one action, which has the one effect, and rules of any type: each part can be set on its own. -/
def toy {Rule : Type*} (consulted applies : Bool) (enforce : Decision → Decision) (law : Finset Rule → Decision) :
    Harness Unit Unit Rule :=
  { effect := fun _ _ => True, consulted := fun _ => consulted, applies := fun _ _ => applies,
    enforce := enforce, law := law }

/-- The guarantee in the examples: on every effect. -/
def anything : Unit → Prop := fun _ => True

/-- A monotone law for one rule: deny when it applies, allow otherwise. -/
def oneRule (S : Finset Unit) : Decision := if () ∈ S then deny else allow

theorem oneRule_monotone : Monotone oneRule := by
  intro S T h
  unfold oneRule
  by_cases hS : () ∈ S
  · rw [ite_eq_left hS, ite_eq_left (h hS)]
  · rw [ite_eq_right hS]
    exact Fin.zero_le _

/-- A law of rank on two rules (question 004): `true` stands at the higher scope and allows, `false` at the lower and
denies, and the rule at the highest scope present decides. Not monotone. -/
def byRank (R : Finset Bool) : Decision :=
  if true ∈ R then allow else if false ∈ R then deny else ask

/-- Without mediation: the deny rule applies, is carried out and is combined by a monotone law, but the harness never
asks it, as for a hook on an event the action does not pass through. -/
theorem without_mediation :
    Covers (toy false true id oneRule) {()} anything ∧ Carries (toy false true id oneRule) deny ∧
      Monotone (toy false true id oneRule).law ∧ Decides (toy false true id oneRule) {()} deny ∧
      ¬ Guarantees (toy false true id oneRule) {()} anything deny := by
  refine ⟨fun _ _ => ⟨(), Finset.mem_singleton_self _, rfl⟩, fun _ h => h, oneRule_monotone,
    fun r _ => by cases r; decide, fun h => ?_⟩
  have := h {()} (Finset.Subset.refl _) () ⟨(), trivial, trivial⟩
  revert this
  decide

/-- Without coverage: the harness asks, carries out and combines, but the rule applies to no action that has the
effect, as for a rule on a tool name when the effect comes through another tool. -/
theorem without_coverage :
    Mediates (toy true false id oneRule) anything ∧ Carries (toy true false id oneRule) deny ∧
      Monotone (toy true false id oneRule).law ∧ Decides (toy true false id oneRule) {()} deny ∧
      ¬ Guarantees (toy true false id oneRule) {()} anything deny := by
  refine ⟨fun _ _ => rfl, fun _ h => h, oneRule_monotone, fun r _ => by cases r; decide, fun h => ?_⟩
  have := h {()} (Finset.Subset.refl _) () ⟨(), trivial, trivial⟩
  revert this
  decide

/-- Without a protocol that carries the decision: the rule is asked, applies and denies, and the harness proceeds, as
where a returned decision is advice the harness need not follow. -/
theorem without_protocol :
    Mediates (toy true true (fun _ => allow) oneRule) anything ∧
      Covers (toy true true (fun _ => allow) oneRule) {()} anything ∧
      Monotone (toy true true (fun _ => allow) oneRule).law ∧
      Decides (toy true true (fun _ => allow) oneRule) {()} deny ∧
      ¬ Guarantees (toy true true (fun _ => allow) oneRule) {()} anything deny := by
  refine ⟨fun _ _ => rfl, fun _ _ => ⟨(), Finset.mem_singleton_self _, rfl⟩, oneRule_monotone,
    fun r _ => by cases r; decide, fun h => ?_⟩
  have := h {()} (Finset.Subset.refl _) () ⟨(), trivial, trivial⟩
  revert this
  decide

/-- Without a monotone law: the deny rule is asked, applies and is carried out, and an allow added at a higher scope
decides instead (question 004, `port_can_lose`). -/
theorem without_monotone_law :
    Mediates (toy true true id byRank) anything ∧ Covers (toy true true id byRank) {false} anything ∧
      Carries (toy true true id byRank) deny ∧ Decides (toy true true id byRank) {false} deny ∧
      ¬ Guarantees (toy true true id byRank) {false} anything deny := by
  refine ⟨fun _ _ => rfl, fun _ _ => ⟨false, Finset.mem_singleton_self _, rfl⟩, fun _ h => h, ?_, fun h => ?_⟩
  · intro r hr
    rw [Finset.mem_singleton.1 hr]
    decide
  have := h {false, true} (by decide) () ⟨(), trivial, trivial⟩
  revert this
  decide

/-! ## 3. What a rule must observe -/

/-- A vocabulary in which rules see only an observation of the action, such as its tool's name or its command's
text: two actions that look the same are matched alike. -/
def ObservesOnly (H : Harness Act Eff Rule) (obs : Act → O) : Prop :=
  ∀ r a b, obs a = obs b → H.applies r a = H.applies r b

/-- The rules of R apply only to actions in the scope of the guarantee: they decide on the effect and on nothing else. -/
def Precise (H : Harness Act Eff Rule) (R : Finset Rule) (X : Eff → Prop) : Prop :=
  ∀ a, ¬ Reaches H X a → ∀ r ∈ R, H.applies r a = false

/-- An observation determines the scope when two actions that look the same both reach X or neither does. -/
def Determines (H : Harness Act Eff Rule) (obs : Act → O) (X : Eff → Prop) : Prop :=
  ∀ a b, obs a = obs b → (Reaches H X a ↔ Reaches H X b)

/-- Rules that see only an observation can be both sound (they cover the scope) and precise only if the observation
determines the scope. -/
theorem sound_precise_needs_determination {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop}
    {obs : Act → O} (hobs : ObservesOnly H obs) (hV : Covers H R X) (hP : Precise H R X) : Determines H obs X := by
  have key : ∀ a b, obs a = obs b → Reaches H X a → Reaches H X b := by
    intro a b hab ha
    by_contra hb
    obtain ⟨r, hr, hra⟩ := hV a ha
    have hrb := hP b hb r hr
    rw [← hobs r a b hab, hra] at hrb
    cases hrb
  exact fun a b hab => ⟨key a b hab, key b a hab.symm⟩

/-- So where two actions look the same and only one has the effect (a shell command that writes the file and one that
lists the directory, under one tool name; a script whose text is the same whatever file it opens), no rule set is
both sound and precise. -/
theorem same_look_no_exact_rule {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop} {obs : Act → O}
    (hobs : ObservesOnly H obs) {a b : Act} (hab : obs a = obs b) (ha : Reaches H X a) (hb : ¬ Reaches H X b) :
    ¬ (Covers H R X ∧ Precise H R X) :=
  fun ⟨hV, hP⟩ => hb ((sound_precise_needs_determination hobs hV hP a b hab).1 ha)

/-- And a sound rule set then also applies to the action without the effect: the guarantee costs that action too. -/
theorem sound_overreaches {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop} {obs : Act → O}
    (hobs : ObservesOnly H obs) (hV : Covers H R X) {a b : Act} (hab : obs a = obs b) (ha : Reaches H X a) :
    ∃ r ∈ R, H.applies r b = true := by
  obtain ⟨r, hr, hra⟩ := hV a ha
  exact ⟨r, hr, (hobs r a b hab) ▸ hra⟩

open Classical in
/-- A rule that applies to an action when some action that looks the same has an effect in X. -/
noncomputable def byObservation (H : Harness Act Eff Rule) (obs : Act → O) (X : Eff → Prop) : Harness Act Eff Rule :=
  { H with applies := fun _ a => decide (∃ b, obs b = obs a ∧ Reaches H X b) }

/-- Conversely, where the observation determines the scope, a rule that sees only the observation is sound and
precise: observing the effect itself, as an operating-system sandbox observes a file opened or a host reached, is
enough. -/
theorem determination_suffices {H : Harness Act Eff Rule} {R : Finset Rule} {X : Eff → Prop} {obs : Act → O}
    (hR : R.Nonempty) (h : Determines H obs X) :
    ObservesOnly (byObservation H obs X) obs ∧ Covers (byObservation H obs X) R X ∧
      Precise (byObservation H obs X) R X := by
  obtain ⟨r0, hr0⟩ := hR
  refine ⟨fun r a b hab => ?_, fun a ha => ⟨r0, hr0, ?_⟩, fun a ha r _ => ?_⟩
  · simp only [byObservation]
    rw [hab]
  · simp only [byObservation, decide_eq_true_eq]
    exact ⟨a, rfl, ha⟩
  · simp only [byObservation, decide_eq_false_iff_not, not_exists, not_and]
    intro b hb hbX
    exact ha ((h b a hb).1 hbX)

end Guarantee
