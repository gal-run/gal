import Enforcement

/-!
# Which rules, at which point: the formal model of question E004

Question E002 proved that a rule about the actions themselves (what must never take effect) is enforced only by a
mechanism that controls every action that can break it (`uncontrolled_action_breaks`). Question E003 found that most
exact rules are not about one action but about what the agent hands over: the files it leaves, the commit it pushes,
the reply it ends with. This model separates the two.

The run changes a state (the files, the branch, the conversation) through a function `apply`, about which nothing is
assumed: any action, through any tool or channel, may change the state in any way. A *release* `r` is the action that
hands the state over: the end of a turn, a push, a merge. A rule about what is handed over says that whenever the
release takes effect, the state just before it satisfies a property `P`.

* `release_gate_enforces`: a mechanism that controls only the release, and refuses it while the state does not satisfy
  `P`, enforces the rule. It needs no control over any other action, so it holds whatever channel changed the state.
* `release_gate_passes_others`: it never touches any other action.
* `between_releases_needs_every_action`: the same property required of every state the run passes through, rather than
  of what is handed over, is again a rule about actions, and a mechanism that misses one action that breaks it cannot
  enforce it.
-/

namespace Enforcement.Points

open Enforcement

variable {Act St : Type}

/-- The state that a run leaves, from the start state `s0` and what each action does. -/
def stateAfter (apply : St → Act → St) (s0 : St) (t : List Act) : St := t.foldl apply s0

/-- The rule about what is handed over: at every release `r`, the state just before it satisfies `P`. -/
def Released (apply : St → Act → St) (s0 : St) (r : Act) (P : St → Prop) : Rule Act :=
  fun t => ∀ pre post, t = pre ++ r :: post → P (stateAfter apply s0 pre)

/-- The rule about every state the run passes through. -/
def Always (apply : St → Act → St) (s0 : St) (P : St → Prop) : Rule Act :=
  fun t => ∀ k, P (stateAfter apply s0 (t.take k))

/-- The release gate: it controls only the release, sees the run, and lets the release through only when the state
satisfies `P`. -/
def releaseGate [DecidableEq Act] (apply : St → Act → St) (s0 : St) (r : Act) (P : St → Prop) [DecidablePred P] :
    Mechanism Act (List Act) where
  see := fun run _ => run
  controls := fun a => decide (a = r)
  decide := fun run => if P (stateAfter apply s0 run) then .allow else .suppress

/-- Splitting a run that ends in an action other than the release: the release lies in the run before it. -/
theorem split_before_last (run pre post : List Act) (a r : Act) (hne : a ≠ r)
    (h : run ++ [a] = pre ++ r :: post) : ∃ post', run = pre ++ r :: post' := by
  rcases List.eq_nil_or_concat post with hp | ⟨post', x, hp⟩
  · subst hp
    have := List.append_inj' h rfl
    exact absurd (List.singleton_inj.mp this.2) hne
  · subst hp
    refine ⟨post', ?_⟩
    have h' : run ++ [a] = (pre ++ r :: post') ++ [x] := by simpa using h
    exact (List.append_inj' h' rfl).1

/-- Splitting a run that ends in the release: either the release is that last one, or it lies before. -/
theorem split_at_release (run pre post : List Act) (r : Act) (h : run ++ [r] = pre ++ r :: post) :
    (pre = run ∧ post = []) ∨ ∃ post', run = pre ++ r :: post' := by
  rcases List.eq_nil_or_concat post with hp | ⟨post', x, hp⟩
  · subst hp
    exact Or.inl ⟨(List.append_inj' h rfl).1.symm, rfl⟩
  · subst hp
    refine Or.inr ⟨post', ?_⟩
    have h' : run ++ [r] = (pre ++ r :: post') ++ [x] := by simpa using h
    exact (List.append_inj' h' rfl).1

/-- Every step the release gate lets happen keeps the rule about what is handed over. -/
theorem release_gate_keeps [DecidableEq Act] (apply : St → Act → St) (s0 : St) (r : Act) (P : St → Prop)
    [DecidablePred P] : Keeps (releaseGate apply s0 r P) (Released apply s0 r P) := by
  intro run a run' hR hs pre post ht
  by_cases har : a = r
  · subst har
    by_cases hP : P (stateAfter apply s0 run)
    · simp [step, releaseGate, hP] at hs
      subst hs
      rcases split_at_release run pre post a ht with ⟨hpre, _⟩ | ⟨post', hrun⟩
      · rw [hpre]; exact hP
      · exact hR pre post' hrun
    · simp [step, releaseGate, hP] at hs
      subst hs
      exact hR pre post ht
  · simp [step, releaseGate, har] at hs
    subst hs
    obtain ⟨post', hrun⟩ := split_before_last run pre post a r har ht
    exact hR pre post' hrun

/-- A gate at the release enforces any decidable rule about what is handed over, whatever the other actions do and
whichever channel they use: it needs to control the release and nothing else. -/
theorem release_gate_enforces [DecidableEq Act] (apply : St → Act → St) (s0 : St) (r : Act) (P : St → Prop)
    [DecidablePred P] : Enforces (releaseGate apply s0 r P) (Released apply s0 r P) :=
  keeps_enforces _ _ (release_gate_keeps apply s0 r P) (fun pre post h => by simp at h)

/-- The release gate lets every action other than the release take effect, unchanged. -/
theorem release_gate_passes_others [DecidableEq Act] (apply : St → Act → St) (s0 : St) (r : Act) (P : St → Prop)
    [DecidablePred P] (run : List Act) (a : Act) (h : a ≠ r) :
    step (releaseGate apply s0 r P) run a = some (run ++ [a]) := by
  simp [step, releaseGate, h]

/-- Required of every state the run passes through, the property is a rule about actions again: one action the
mechanism does not control that breaks it from the start state defeats every mechanism. -/
theorem between_releases_needs_every_action {Obs : Type} (M : Mechanism Act Obs) (apply : St → Act → St) (s0 : St)
    (P : St → Prop) (a : Act) (hc : M.controls a = false) (hP : ¬ P (apply s0 a)) :
    ¬ Enforces M (Always apply s0 P) :=
  uncontrolled_action_breaks M _ a hc (fun h => hP (by simpa [stateAfter] using h 1))

end Enforcement.Points
