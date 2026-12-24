/-
What repositories-api may take away, and where a link may lead: written without looking at how it does it.
Check it with: lean Reports.lean
-/

abbrev Team := Nat
abbrev Project := Nat

/-- Who a report comes from: a computer has sent it, or this service has read it at GitHub. -/
inductive Source | computer | github
deriving DecidableEq

/-- What is there of each project of each team. -/
abbrev Kept := Team → Project → Option Source

inductive Step
  | put (from_ : Source) (t : Team) (p : Project)
  /-- This service takes away what it no longer finds at GitHub. -/
  | gone (t : Team) (p : Project)

def step (k : Kept) : Step → Kept
  | .put s t p => fun t' p' => if t' = t ∧ p' = p then some s else k t' p'
  | .gone t p => fun t' p' => if t' = t ∧ p' = p ∧ k t' p' = some .github then none else k t' p'

def about : Step → Team × Project
  | .put _ t p => (t, p)
  | .gone t p => (t, p)

/-- What a computer has sent isn't taken away. -/
theorem a_computers_report_stays (k : Kept) (t : Team) (p : Project) (h : k t p = some .computer) :
    step k (.gone t p) t p = some .computer := by simp [step, h]

/-- What was read at GitHub goes. -/
theorem what_was_read_goes (k : Kept) (t : Team) (p : Project) (h : k t p = some .github) :
    step k (.gone t p) t p = none := by simp [step, h]

/-- Taking away what isn't there does nothing, so it can be tried again. -/
theorem twice_is_once (k : Kept) (t : Team) (p : Project) :
    step (step k (.gone t p)) (.gone t p) = step k (.gone t p) := by
  funext t' p'
  by_cases h : t' = t ∧ p' = p ∧ k t' p' = some .github <;> simp [step, h]

/-- Nothing happens to another project or another team. -/
theorem others_stay (k : Kept) (s : Step) (t : Team) (p : Project) (h : about s ≠ (t, p)) : step k s t p = k t p := by
  cases s with
  | put s t' p' =>
    have : ¬(t = t' ∧ p = p') := fun e => h (by simp [about, e.1, e.2])
    simp [step, this]
  | gone t' p' =>
    have : ¬(t = t' ∧ p = p' ∧ k t p = some .github) := fun e => h (by simp [about, e.1, e.2.1])
    simp [step, this]

/-- Once a computer has sent a report, it stays until a newer one comes, whatever this service takes away. -/
theorem it_stays_until_a_newer_one (k : Kept) (t : Team) (p : Project) (later : List Step)
    (h : k t p = some .computer) (none_newer : ∀ s ∈ later, ∀ from_, s ≠ .put from_ t p) :
    later.foldl step k t p = some .computer := by
  induction later generalizing k with
  | nil => simpa using h
  | cons s rest ih =>
    apply ih
    · by_cases e : about s = (t, p)
      · cases s with
        | put f t' p' =>
          simp only [about, Prod.mk.injEq] at e
          obtain ⟨rfl, rfl⟩ := e
          exact absurd rfl (none_newer (.put f t' p') (by simp) f)
        | gone t' p' =>
          simp only [about, Prod.mk.injEq] at e
          rw [e.1, e.2]; exact a_computers_report_stays k t p h
      · rw [others_stay k s t p e]; exact h
    · exact fun s m => none_newer s (by simp [m])

/-! ## Links

A place is the list of folders from the top of a repository. A link can stand for a folder. Then `..` behind it goes up from where the link leads, not
from where the path looks to be. -/

abbrev Place := List String

inductive Part | up | down (name : String)

/-- Follows a path as a computer does. `none` is a place above the top. -/
def walk (link : Place → Option Place) : Place → List Part → Option Place
  | at_, [] => some at_
  | [], .up :: _ => none
  | at_, .up :: rest => walk link at_.dropLast rest
  | at_, .down n :: rest => walk link ((link (at_ ++ [n])).getD (at_ ++ [n])) rest

/-- All the way up, and down to a place: what the service writes into each link. -/
def straight (from_ to : Place) : List Part := List.replicate from_.length .up ++ to.map .down

theorem down_arrives (link : Place → Option Place) (at_ to : Place) (real : ∀ q, q <+: to → link (at_ ++ q) = none) :
    walk link at_ (to.map .down) = some (at_ ++ to) := by
  induction to generalizing at_ with
  | nil => simp [walk]
  | cons n rest ih =>
    have first : link (at_ ++ [n]) = none := real [n] (by simp)
    have step1 : walk link at_ ((n :: rest).map .down) = walk link (at_ ++ [n]) (rest.map .down) := by
      cases at_ <;> simp_all [walk]
    rw [step1, ih (at_ ++ [n])]
    · simp
    · intro q hq
      have := real (n :: q) (by simpa using hq)
      simpa using this

/-- Such a path leads to that place and not out, if no folder on the way down is a link itself. -/
theorem straight_arrives (link : Place → Option Place) (from_ to : Place) (real : ∀ q, q <+: to → link q = none) :
    walk link from_ (straight from_ to) = some to := by
  have up : ∀ (n : Nat) (at_ : Place) (rest : List Part), at_.length = n →
      walk link at_ (List.replicate n .up ++ rest) = walk link [] rest := by
    intro n
    induction n with
    | zero => intro at_ rest h; simp [List.length_eq_zero_iff.mp h]
    | succ n ih =>
      intro at_ rest h
      cases at_ with
      | nil => simp at h
      | cons a more =>
        simp only [List.replicate_succ, List.cons_append, walk]
        exact ih _ _ (by simp at h ⊢; omega)
  rw [straight, up _ _ _ rfl]
  simpa using down_arrives link [] to (by simpa using real)

/-- Why the text of a link isn't taken as it is: `x/y/z/s/../../f` looks like `x/y/f`, but s leads to the folder a, and from there it goes out. -/
example : walk (fun p => if p = ["x", "y", "z", "s"] then some ["a"] else none) []
    [.down "x", .down "y", .down "z", .down "s", .up, .up, .down "f"] = none := by simp [walk]
