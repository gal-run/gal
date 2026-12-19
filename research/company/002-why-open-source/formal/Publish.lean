/-!
# Publishing without a second source (study 002)

Each item has a list of places where it is maintained. Publishing should leave exactly one: the public repository.
A *move* does that. A *copy* leaves the closed copy behind, and then both have to be maintained. The procedure publishes
only items without a secrecy reason ([study 003](../../003-trade-secrets/)). Publication goes to a mirror whose history
only grows, so a published item cannot be withdrawn, which is why review comes before it.
-/

inductive Loc where
  | closedTree
  | publicTree
  deriving DecidableEq, Repr

/-- Where each item is maintained. -/
abbrev Places (α : Type) := α → List Loc

/-- One maintained place per item. -/
def singleSource {α : Type} (p : Places α) : Prop := ∀ a, (p a).length ≤ 1

/-- Publish `a` by moving it: the public repository becomes its only place. -/
def move {α : Type} [DecidableEq α] (p : Places α) (a : α) : Places α :=
  fun b => if b = a then [.publicTree] else p b

/-- Publish `a` by copying it: the public place is added and the closed one stays. -/
def copy {α : Type} [DecidableEq α] (p : Places α) (a : α) : Places α :=
  fun b => if b = a then .publicTree :: p b else p b

theorem move_keeps_single_source {α : Type} [DecidableEq α] (p : Places α) (a : α) (h : singleSource p) :
    singleSource (move p a) := by
  intro b
  unfold move
  by_cases hb : b = a
  · simp [hb]
  · simp [hb]; exact h b

theorem copy_makes_two_sources {α : Type} [DecidableEq α] (p : Places α) (a : α) (h : p a = [.closedTree]) :
    ¬ singleSource (copy p a) := by
  intro hs
  have := hs a
  simp [copy, h] at this

/-- The procedure: an item with a secrecy reason is left where it is; any other item is moved. -/
def publishIfAllowed {α : Type} [DecidableEq α] (blocked : α → Bool) (p : Places α) (a : α) : Places α :=
  if blocked a then p else move p a

theorem never_publishes_a_blocked_item {α : Type} [DecidableEq α] (blocked : α → Bool) (p : Places α) (a : α)
    (hb : blocked a = true) (hnot : Loc.publicTree ∉ p a) : Loc.publicTree ∉ publishIfAllowed blocked p a a := by
  simp [publishIfAllowed, hb, hnot]

theorem the_procedure_keeps_single_source {α : Type} [DecidableEq α] (blocked : α → Bool) (p : Places α) (a : α)
    (h : singleSource p) : singleSource (publishIfAllowed blocked p a) := by
  unfold publishIfAllowed
  split
  · exact h
  · exact move_keeps_single_source p a h

/-- The public mirror's history: each publication appends; nothing in it is ever removed. -/
def appendPublished {σ : Type} (history : List σ) (snapshot : σ) : List σ := history ++ [snapshot]

theorem publication_only_grows {σ : Type} (history : List σ) (snapshot : σ) (x : σ) (hx : x ∈ history) :
    x ∈ appendPublished history snapshot := by
  simp [appendPublished, hx]

theorem publication_is_irreversible {σ : Type} (history : List σ) (steps : List σ) (x : σ) (hx : x ∈ history) :
    x ∈ steps.foldl appendPublished history := by
  induction steps generalizing history with
  | nil => simpa using hx
  | cons s rest ih => exact ih (appendPublished history s) (publication_only_grows history s x hx)
