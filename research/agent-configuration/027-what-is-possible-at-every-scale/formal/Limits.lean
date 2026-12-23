import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Pi
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic
/-! The limits of agent configuration, from one bit to many agents. The loop is the one of study 023: the latest event comes first. -/
open Finset

/-- A configuration for runs of at most n steps. `History` stands for the places where the model is asked. What goes in there, and what comes of each answer. -/
abbrev Configuration (History Input Output Outcome : Type*) := (History → Input) × (History → Output → Outcome)

/-! ## A. Down: the smallest difference -/

/-- Two configurations differ exactly when there is one place at which they differ: another input at one history, or another outcome for one history and one answer. Below that there is nothing. -/
theorem the_smallest_difference {H X O S : Type*} (c c' : Configuration H X O S) : c ≠ c' ↔ (∃ h, c.1 h ≠ c'.1 h) ∨ ∃ h o, c.2 h o ≠ c'.2 h o := by
  rw [Ne, Prod.ext_iff, not_and_or, funext_iff, funext_iff]
  push Not
  simp only [ne_eq, funext_iff, not_forall]

/-- A control that permits or refuses is a set of pairs (history, action): one bit for each pair. -/
theorem controls_are_bits {H A : Type*} [Fintype H] [Fintype A] [DecidableEq H] [DecidableEq A] : Fintype.card (H → A → Bool) = 2 ^ (Fintype.card A * Fintype.card H) := by
  simp [pow_mul]

/-! ## B. How many -/

/-- The histories at which the model is asked in a run of n steps: every list of fewer than n answers. -/
def asked (O : ℕ) (n : ℕ) : ℕ := ∑ k ∈ range n, O ^ k

/-- There are exactly this many configurations. -/
theorem how_many {H X O S : Type*} [Fintype H] [Fintype X] [Fintype O] [Fintype S] [DecidableEq H] [DecidableEq O] :
    Fintype.card (Configuration H X O S) = Fintype.card X ^ Fintype.card H * Fintype.card S ^ (Fintype.card O * Fintype.card H) := by
  simp [Configuration, Fintype.card_prod, pow_mul]

/-- The places where the model is asked, counted: lists of fewer than n answers. -/
theorem places_are_counted (O : Type*) [Fintype O] (n : ℕ) : Fintype.card (Σ k : Fin n, Fin k → O) = asked (Fintype.card O) n := by
  simp only [Fintype.card_sigma, Fintype.card_fun, Fintype.card_fin, asked]
  exact Fin.sum_univ_eq_sum_range (fun k => Fintype.card O ^ k) n

/-- A file of b bits says at most 2^b things. So if there are more configurations, some can't be said, in whatever format. -/
theorem most_cannot_be_written {C : Type*} [Fintype C] (b : ℕ) (means : (Fin b → Bool) → C) (more : 2 ^ b < Fintype.card C) : ∃ c, ∀ file, means file ≠ c := by
  by_contra h
  push Not at h
  have := Fintype.card_le_of_surjective means h
  simp at this; omega

/-- And no more than 2^b of them can be said. -/
theorem written_at_most {C : Type*} [Fintype C] [DecidableEq C] (b : ℕ) (means : (Fin b → Bool) → C) : (univ.image means).card ≤ 2 ^ b := by
  calc _ ≤ (univ : Finset (Fin b → Bool)).card := card_image_le
    _ = 2 ^ b := by simp

/-- Items see the past only through their conditions. With k conditions and a patterns of actions a file tells at most 2^k * 2^a cases apart. -/
theorem cases_apart {Past Action R : Type*} [DecidableEq R] (k a : ℕ) (condition : Past → Fin k → Bool) (pattern : Action → Fin a → Bool) (rule : (Fin k → Bool) → (Fin a → Bool) → R) (S : Finset (Past × Action)) :
    (S.image fun p => rule (condition p.1) (pattern p.2)).card ≤ 2 ^ k * 2 ^ a := by
  have : (S.image fun p => rule (condition p.1) (pattern p.2)) ⊆ (univ : Finset ((Fin k → Bool) × (Fin a → Bool))).image fun q => rule q.1 q.2 := by
    intro r hr
    obtain ⟨p, _, rfl⟩ := mem_image.1 hr
    exact mem_image.2 ⟨(condition p.1, pattern p.2), mem_univ _, rfl⟩
  calc _ ≤ _ := card_le_card this
    _ ≤ (univ : Finset ((Fin k → Bool) × (Fin a → Bool))).card := card_image_le
    _ = 2 ^ k * 2 ^ a := by simp

/-! ## C. Out: many agents are one -/

variable {Event Input Output : Type*}

/-- One agent, as in study 023. -/
def run (g : List Event → Input) (c : List Event → Output → Event) (m : ℕ → Input → Output) (s : List Event) : ℕ → List Event
  | 0 => s
  | n + 1 => c (run g c m s n) (m n (g (run g c m s n))) :: run g c m s n

/-- Many agents, each with its own guidance, controls and model. `next` says whose turn it is, and may look at everything that happened. What an agent doesn't see is what its own guidance leaves out. -/
def fabric {Agent : Type*} (next : List Event → Agent) (g : Agent → List Event → Input) (c : Agent → List Event → Output → Event) (m : Agent → ℕ → Input → Output) (s : List Event) : ℕ → List Event
  | 0 => s
  | n + 1 =>
    let h := fabric next g c m s n
    c (next h) h (m (next h) n (g (next h) h)) :: h

/-- Any number of agents equals one agent, whose context also says whose turn it is. So whatever is true of one agent, whatever its model, is true of all of them together. -/
theorem many_agents_are_one {Agent : Type*} (next : List Event → Agent) (g : Agent → List Event → Input) (c : Agent → List Event → Output → Event) (m : Agent → ℕ → Input → Output) (s : List Event) :
    ∀ n, fabric next g c m s n = run (fun h => (next h, g (next h) h)) (fun h o => c (next h) h o) (fun n (x : Agent × Input) => m x.1 n x.2) s n := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih => simp only [fabric, run, ih]

/-- A chain of steps in which each needs the one before takes as many moments as it has steps, with any number of agents. -/
theorem a_chain_takes_its_length (at_ : ℕ → ℕ) (D : ℕ) (needs : ∀ i, i + 1 < D → at_ i < at_ (i + 1)) : ∀ i, i < D → i ≤ at_ i := by
  intro i
  induction i with
  | zero => intro _; omega
  | succ i ih => intro h; have := ih (by omega); have := needs i h; omega

/-! ## D. What can be done at all -/

/-- D1. If from every good history there is an outcome that keeps it good, there are controls that keep every run good, whatever the model answers and whatever the guidance says. -/
theorem what_can_be_refused_can_be_enforced [Nonempty Event] (good : List Event → Prop) (keep : ∀ h, good h → ∃ e, good (e :: h)) :
    ∃ c : List Event → Output → Event, ∀ (g : List Event → Input) (m : ℕ → Input → Output) (s : List Event), good s → ∀ n, good (run g c m s n) := by
  classical
  obtain ⟨e₀⟩ := ‹Nonempty Event›
  refine ⟨fun h _ => if hg : good h then (keep h hg).choose else e₀, fun g m s hs n => ?_⟩
  induction n with
  | zero => exact hs
  | succ n ih => simp only [run, dite_eq_left ih]; exact (keep _ ih).choose_spec

/-- D1, the other way. If some good history has no good outcome, no controls keep a run good that comes there. -/
theorem what_cannot_be_refused_cannot (good : List Event → Prop) (h : List Event) (stuck : ∀ e, ¬ good (e :: h)) (c : List Event → Output → Event) (g : List Event → Input) (m : ℕ → Input → Output) :
    ¬ good (run g c m h 1) := stuck _

/-- D2. If at every point there is an answer that doesn't finish the task, there is a model that never finishes it. No configuration can promise the opposite for all models. -/
theorem nobody_can_promise_success (g : List Event → Input) (c : List Event → Output → Event) (done : List Event → Prop) (s : List Event) (start : ¬ done s) (idle : ∀ h, ¬ done h → ∃ o, ¬ done (c h o :: h)) :
    ∃ m : ℕ → Input → Output, ∀ n, ¬ done (run g c m s n) := by
  classical
  have o₀ : Output := (idle s start).choose
  let a : List Event → Output := fun h => if hd : ¬ done h then (idle h hd).choose else o₀
  let H : ℕ → List Event := fun n => Nat.rec s (fun _ h => c h (a h) :: h) n
  have hH : ∀ n, ¬ done (H n) := by
    intro n
    induction n with
    | zero => exact start
    | succ n ih =>
      have e : H (n + 1) = c (H n) (a (H n)) :: H n := rfl
      rw [e]; simp only [a, dite_eq_left ih]; exact (idle _ ih).choose_spec
  refine ⟨fun n _ => a (H n), fun n => ?_⟩
  have key : ∀ n, run g c (fun n _ => a (H n)) s n = H n := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => simp only [run, ih]; rfl
  rw [key]; exact hH n

/-! ## E. A slip and a wish -/

/-- A reader that takes a change when somebody wants it takes the same change when it is a slip. It sees only the text. -/
theorem a_slip_and_a_wish {Text C : Type*} (read : Text → Option C) (wished slipped : Text) (same : wished = slipped) (taken : (read wished).isSome) : (read slipped).isSome := same ▸ taken

/-- If a reader refuses every text that is one slip away from a good one, nobody can come from one good text to another by a single slip. Every wish then needs two changes at once. -/
theorem no_slip_unseen_no_small_step {Text C : Type*} (slip : Text → Text → Prop) (read : Text → Option C) (all_seen : ∀ t t', slip t t' → (read t).isSome → read t' = none) :
    ∀ t t', (read t).isSome → (read t').isSome → ¬ slip t t' := by
  intro t t' h h' st
  rw [all_seen t t' st h] at h'; cases h'

#print axioms the_smallest_difference
#print axioms controls_are_bits
#print axioms how_many
#print axioms places_are_counted
#print axioms most_cannot_be_written
#print axioms written_at_most
#print axioms cases_apart
#print axioms many_agents_are_one
#print axioms a_chain_takes_its_length
#print axioms what_can_be_refused_can_be_enforced
#print axioms what_cannot_be_refused_cannot
#print axioms nobody_can_promise_success
#print axioms a_slip_and_a_wish
#print axioms no_slip_unseen_no_small_step
