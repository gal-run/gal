import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.BigOperators
/-
Which properties define a configuration, and what is the simplest harness that can have them all?

The rule is that of physics: a property is what can make a difference to something that one can observe. What one can observe of an agent is its run, the list of everything that happened.
A model is whatever answers. We assume nothing about it, not even that it answers the same way twice, so it may depend on the step.
-/
variable {Event Input Output : Type*}

/-- The simplest harness. It makes the model's input from what happened so far, and turns the model's answer into what happens next. The latest event comes first. -/
def run (input : List Event → Input) (effect : List Event → Output → Event) (model : ℕ → Input → Output) : ℕ → List Event
  | 0 => []
  | n + 1 => effect (run input effect model n) (model n (input (run input effect model n))) :: run input effect model n

/-- What happens when these answers are given, whoever gives them. The latest answer comes first. -/
def path (effect : List Event → Output → Event) : List Output → List Event
  | [] => []
  | o :: os => effect (path effect os) o :: path effect os

/-- A run up to step n depends only on the answers before n. -/
theorem run_before (input : List Event → Input) (effect : List Event → Output → Event) (m m' : ℕ → Input → Output) (n : ℕ) (h : ∀ k < n, m k = m' k) : run input effect m n = run input effect m' n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have e := ih fun k hk => h k (Nat.lt_succ_of_lt hk)
    simp only [run, e, h n (Nat.lt_succ_self n)]

/-- For all answers there is a model that gives them, in every harness. -/
theorem some_model_gives (os : List Output) (o' : Output) : ∃ model : ℕ → Input → Output, ∀ (input : List Event → Input) (effect : List Event → Output → Event), run input effect model os.length = path effect os := by
  induction os with
  | nil => exact ⟨fun _ _ => o', fun _ _ => rfl⟩
  | cons o os ih =>
    obtain ⟨m, hm⟩ := ih
    refine ⟨fun k i => if k = os.length then o else m k i, fun input effect => ?_⟩
    have e : run input effect (fun k i => if k = os.length then o else m k i) os.length = path effect os := by
      rw [← hm input effect]
      refine run_before _ _ _ _ _ fun k hk => ?_
      funext i
      simp [Nat.ne_of_lt hk]
    simp only [List.length_cons, run, path, e, ite_true]

/-- What comes of an answer is a property. If two configurations can't be told apart by any run of any model, then every answer has the same effect in both, wherever a run can come. -/
theorem effects_can_be_seen (input input' : List Event → Input) (effect effect' : List Event → Output → Event) (same : ∀ (model : ℕ → Input → Output) n, run input effect model n = run input' effect' model n)
    (os : List Output) : path effect os = path effect' os := by
  cases os with
  | nil => rfl
  | cons o os =>
    obtain ⟨m, hm⟩ := some_model_gives (Event := Event) (Input := Input) (o :: os) o
    rw [← hm input effect, ← hm input' effect', same]

/-- What goes in is a property too, wherever the answer matters. -/
theorem inputs_can_be_seen (input input' : List Event → Input) (effect effect' : List Event → Output → Event) (same : ∀ (model : ℕ → Input → Output) n, run input effect model n = run input' effect' model n)
    (os : List Output) (a b : Output) (matters : effect (path effect os) a ≠ effect (path effect os) b) : input (path effect os) = input' (path effect os) := by
  classical
  by_contra differ
  obtain ⟨m, hm⟩ := some_model_gives (Event := Event) (Input := Input) os a
  let m' : ℕ → Input → Output := fun k i => if k = os.length then (if i = input (path effect os) then a else b) else m k i
  have before : ∀ (i : List Event → Input) (e : List Event → Output → Event), run i e m' os.length = path e os := by
    intro i e
    rw [← hm i e]
    refine run_before _ _ _ _ _ fun k hk => ?_
    funext x
    simp [m', Nat.ne_of_lt hk]
  have h := same m' (os.length + 1)
  have p := effects_can_be_seen input input' effect effect' same os
  have q := effects_can_be_seen input input' effect effect' same (b :: os)
  simp only [run, before, ← p] at h
  simp only [path, ← p, List.cons.injEq, and_true] at q
  have h₁ := (List.cons.inj h).1
  simp only [m', ite_true, ite_eq_right (Ne.symm differ), ← q] at h₁
  exact matters h₁

/-- Nothing else is a property. Two configurations with the same inputs and the same effects, wherever a run can come, give the same run with every model. Names, formats and places of files are not in it. -/
theorem nothing_else_can_be_seen (input input' : List Event → Input) (effect effect' : List Event → Output → Event) (hp : ∀ os, path effect os = path effect' os) (hi : ∀ os, input (path effect os) = input' (path effect os))
    (model : ℕ → Input → Output) (n : ℕ) : run input effect model n = run input' effect' model n := by
  have key : ∀ n, ∃ os : List Output, run input effect model n = path effect os ∧ run input' effect' model n = path effect os := by
    intro n
    induction n with
    | zero => exact ⟨[], rfl, rfl⟩
    | succ n ih =>
      obtain ⟨os, h, h'⟩ := ih
      refine ⟨model n (input (path effect os)) :: os, by simp only [run, path, h], ?_⟩
      have q := hp (model n (input (path effect os)) :: os)
      simp only [path, ← hp os] at q
      simp only [run, path, h', ← hi os, q]
  obtain ⟨os, h, h'⟩ := key n
  rw [h, h']

/-- The two together: where every answer matters, a configuration is exactly what goes in and what comes of the answer. -/
theorem same_configuration_iff (input input' : List Event → Input) (effect effect' : List Event → Output → Event) (matters : ∀ os, ∃ a b, effect (path effect os) a ≠ effect (path effect os) b) :
    (∀ (model : ℕ → Input → Output) n, run input effect model n = run input' effect' model n) ↔ ∀ os, path effect os = path effect' os ∧ input (path effect os) = input' (path effect os) :=
  ⟨fun same os => ⟨effects_can_be_seen input input' effect effect' same os, let ⟨a, b, h⟩ := matters os; inputs_can_be_seen input input' effect effect' same os a b h⟩,
   fun h => nothing_else_can_be_seen input input' effect effect' (fun os => (h os).1) fun os => (h os).2⟩

/-! ## The simplest harness is enough for all of them -/

/-- Any program around a model: it has a state of its own, shows the model something, and moves on with the answer. Files, memory, tools, subagents and the world are in the state. -/
def anyHarness {State Seen : Type*} (start : State) (present : State → Input) (next : State → Output → Seen × State) (model : ℕ → Input → Output) : ℕ → State × List (Output × Seen)
  | 0 => (start, [])
  | n + 1 =>
    let s := anyHarness start present next model n
    let o := model n (present s.1)
    ((next s.1 o).2, (o, (next s.1 o).1) :: s.2)

/-- Every harness is the simplest one with the right two functions, as long as the answers are written down. Whatever it is made of, nothing is lost by saying it as what goes in and what comes out. -/
theorem every_harness_is_this_one {State Seen : Type*} (start : State) (present : State → Input) (next : State → Output → Seen × State) :
    ∃ (input : List (Output × Seen) → Input) (effect : List (Output × Seen) → Output → Output × Seen), ∀ (model : ℕ → Input → Output) n, run input effect model n = (anyHarness start present next model n).2 := by
  let state : List (Output × Seen) → State := List.foldr (fun x s => (next s x.1).2) start
  refine ⟨fun h => present (state h), fun h o => (o, (next (state h) o).1), fun model n => ?_⟩
  have key : run (fun h => present (state h)) (fun h o => (o, (next (state h) o).1)) model n = (anyHarness start present next model n).2 ∧ state (anyHarness start present next model n).2 = (anyHarness start present next model n).1 := by
    induction n with
    | zero => exact ⟨rfl, rfl⟩
    | succ n ih =>
      obtain ⟨h, s⟩ := ih
      refine ⟨by simp only [run, anyHarness, h, s], ?_⟩
      simp only [anyHarness, state, List.foldr_cons]
      simp only [state] at s
      rw [s]
  exact key.1

/-! ## What fits -/

/-- A text that can settle k free yes-or-no decisions in every way must have at least 2^k forms. With V tokens and N places there are V^N, so k is at most N log₂ V. -/
theorem what_fits (V N k : ℕ) (settles : (Fin N → Fin V) → (Fin k → Bool)) (every : Function.Surjective settles) : 2 ^ k ≤ V ^ N := by
  have h := Fintype.card_le_of_surjective settles every
  rwa [Fintype.card_fun, Fintype.card_fun, Fintype.card_bool, Fintype.card_fin, Fintype.card_fin, Fintype.card_fin] at h

#print axioms effects_can_be_seen
#print axioms inputs_can_be_seen
#print axioms nothing_else_can_be_seen
#print axioms same_configuration_iff
#print axioms every_harness_is_this_one
#print axioms what_fits
