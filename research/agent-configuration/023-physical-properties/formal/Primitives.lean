import Mathlib.Data.Set.Finite.Lattice
import Mathlib.Logic.Function.Basic

/-! What a property is, what a primitive is, and which there are.

A *property* is something that a configuration has: whatever all equal configurations have in common. Two configurations are equal if they give the same run with every model.
A *primitive* is something that one does, and that can't be done by means of the others. The primitive of an agent is the query (`Query.lean`). Here are the two of whoever configures it:
to write one question, and to write what follows from one answer. -/

namespace Primitives

variable {Event Input Output : Type*}

/-- The question at each moment, and what follows from each answer. -/
abbrev Configuration (Event Input Output : Type*) := (List Event → Input) × (List Event → Output → Event)

def run (C : Configuration Event Input Output) (model : ℕ → Input → Output) : ℕ → List Event
  | 0 => []
  | n + 1 => C.2 (run C model n) (model n (C.1 (run C model n))) :: run C model n

/-! ## Properties -/

def Equal (C C' : Configuration Event Input Output) : Prop := ∀ model n, run C model n = run C' model n

/-- A property has the same value for all equal configurations. -/
def IsProperty {A : Type*} (P : Configuration Event Input Output → A) : Prop := ∀ C C', Equal C C' → P C = P C'

/-- What happened after these answers, whoever gave them. -/
def path (C : Configuration Event Input Output) : List Output → List Event
  | [] => []
  | o :: os => C.2 (path C os) o :: path C os

lemma every_run_is_a_path (C : Configuration Event Input Output) (model : ℕ → Input → Output) (n : ℕ) : ∃ os, os.length = n ∧ run C model n = path C os := by
  induction n with
  | zero => exact ⟨[], rfl, rfl⟩
  | succ n ih =>
    obtain ⟨os, length, same⟩ := ih
    exact ⟨model n (C.1 (path C os)) :: os, by simp [length], by simp [run, path, same]⟩

/-- Every property follows from the two functions. If they are the same wherever a run can come, no property of the two configurations differs. -/
theorem every_property_follows_from_the_two {A : Type*} (P : Configuration Event Input Output → A) (property : IsProperty P) (C C' : Configuration Event Input Output)
    (consequences : ∀ os o, C.2 (path C os) o = C'.2 (path C os) o) (questions : ∀ os, C.1 (path C os) = C'.1 (path C os)) : P C = P C' := by
  refine property _ _ fun model n => ?_
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨os, _, here⟩ := every_run_is_a_path C model n
    simp only [run, ← ih, here, questions, consequences]

/-- Neither of the two follows from the other: with the same questions there are configurations that aren't equal, and with the same consequences too. -/
theorem neither_follows_from_the_other :
    (∃ C C' : Configuration Bool Bool Bool, C.1 = C'.1 ∧ ¬ Equal C C') ∧ ∃ C C' : Configuration Bool Bool Bool, C.2 = C'.2 ∧ ¬ Equal C C' := by
  refine ⟨⟨(fun _ => true, fun _ o => o), (fun _ => true, fun _ o => !o), rfl, fun h => ?_⟩, ⟨(fun _ => true, fun _ o => o), (fun _ => false, fun _ o => o), rfl, fun h => ?_⟩⟩
  · simpa [run] using h (fun _ x => x) 1
  · simpa [run] using h (fun _ x => x) 1

/-- How it is written is no property. If two different files give equal configurations, no property says which of the two it was: not its name, its format or its place. -/
theorem how_it_is_written_is_no_property {File : Type*} (read : File → Configuration Event Input Output) (f f' : File) (differ : f ≠ f') (same : Equal (read f) (read f')) :
    ¬ ∃ P : Configuration Event Input Output → File, IsProperty P ∧ ∀ x, P (read x) = x := by
  rintro ⟨P, property, tells⟩
  exact differ (by rw [← tells f, ← tells f', property _ _ same])

/-! ## Primitives of configuring -/

/-- The two things that one can do to a configuration. -/
inductive Change (Event Input Output : Type*) where
  | question : List Event → Input → Change Event Input Output
  | consequence : List Event → Output → Event → Change Event Input Output

variable [DecidableEq Event] [DecidableEq Output]

def Change.apply (C : Configuration Event Input Output) : Change Event Input Output → Configuration Event Input Output
  | .question h x => (Function.update C.1 h x, C.2)
  | .consequence h o e => (C.1, Function.update C.2 h (Function.update (C.2 h) o e))

/-- One after the other. -/
def write (C : Configuration Event Input Output) (l : List (Change Event Input Output)) : Configuration Event Input Output := l.foldl Change.apply C

lemma write_both (C : Configuration Event Input Output) (l l' : List (Change Event Input Output)) : write C (l ++ l') = write (write C l) l' := List.foldl_append

/-- Who only writes questions never changes what follows from an answer. -/
theorem questions_change_no_consequence (l : List (Change Event Input Output)) (only : ∀ a ∈ l, ∃ h x, a = .question h x) (C : Configuration Event Input Output) : (write C l).2 = C.2 := by
  induction l generalizing C with
  | nil => rfl
  | cons a l ih =>
    obtain ⟨h, x, rfl⟩ := only a (by simp)
    exact ih (fun b hb => only b (by simp [hb])) _

/-- Who only writes consequences never changes a question. -/
theorem consequences_change_no_question (l : List (Change Event Input Output)) (only : ∀ a ∈ l, ∃ h o e, a = .consequence h o e) (C : Configuration Event Input Output) : (write C l).1 = C.1 := by
  induction l generalizing C with
  | nil => rfl
  | cons a l ih =>
    obtain ⟨h, o, e, rfl⟩ := only a (by simp)
    exact ih (fun b hb => only b (by simp [hb])) _

/-- The two are enough. Any configuration becomes any other that differs from it in finitely many places. -/
theorem the_two_changes_are_enough (C C' : Configuration Event Input Output) (questions : {h | C.1 h ≠ C'.1 h}.Finite) (consequences : {p : List Event × Output | C.2 p.1 p.2 ≠ C'.2 p.1 p.2}.Finite) :
    ∃ l, write C l = C' := by
  classical
  have first : ∀ (s : Finset (List Event)) (C : Configuration Event Input Output), ∃ l, write C l = (fun h => if h ∈ s then C'.1 h else C.1 h, C.2) := by
    intro s
    induction s using Finset.induction_on with
    | empty => exact fun C => ⟨[], by simp [write]⟩
    | insert a s _ ih =>
      intro C
      obtain ⟨l, hl⟩ := ih C
      refine ⟨l ++ [.question a (C'.1 a)], ?_⟩
      rw [write_both, hl]
      refine Prod.ext (funext fun h => ?_) rfl
      by_cases e : h = a
      · subst e; simp [write, Change.apply]
      · simp [write, Change.apply, e]
  have second : ∀ (s : Finset (List Event × Output)) (C : Configuration Event Input Output), ∃ l, write C l = (C.1, fun h o => if (h, o) ∈ s then C'.2 h o else C.2 h o) := by
    intro s
    induction s using Finset.induction_on with
    | empty => exact fun C => ⟨[], by simp [write]⟩
    | insert a s _ ih =>
      intro C
      obtain ⟨l, hl⟩ := ih C
      refine ⟨l ++ [.consequence a.1 a.2 (C'.2 a.1 a.2)], ?_⟩
      rw [write_both, hl]
      refine Prod.ext rfl (funext fun h => funext fun o => ?_)
      by_cases e : h = a.1
      · subst e
        by_cases f : o = a.2
        · subst f; simp [write, Change.apply]
        · simp [write, Change.apply, Prod.ext_iff, f]
      · simp [write, Change.apply, Prod.ext_iff, e]
  obtain ⟨l, hl⟩ := first questions.toFinset C
  obtain ⟨l', hl'⟩ := second consequences.toFinset (write C l)
  refine ⟨l ++ l', ?_⟩
  rw [write_both, hl', hl]
  refine Prod.ext (funext fun h => ?_) (funext fun h => funext fun o => ?_)
  · by_cases e : C.1 h = C'.1 h <;> simp [e]
  · by_cases e : C.2 h o = C'.2 h o <;> simp [e]

omit [DecidableEq Event] [DecidableEq Output] in
lemma few_short_lists [Finite Output] (n : ℕ) : {os : List Output | os.length ≤ n}.Finite := by
  induction n with
  | zero => exact (Set.finite_singleton []).subset fun os h => by simpa using h
  | succ n ih =>
    refine ((Set.finite_iUnion fun o : Output => ih.image (o :: ·)).insert []).subset fun os h => ?_
    cases os with
    | nil => exact Or.inl rfl
    | cons o os => exact Or.inr (Set.mem_iUnion.2 ⟨o, os, by simpa using h, rfl⟩)

/-- For all work that ends, finitely many changes are enough: after them, every model gives the same run as with the other configuration, up to any step that one chooses. -/
theorem finitely_many_changes_for_work_that_ends [Finite Output] (C C' : Configuration Event Input Output) (n : ℕ) :
    ∃ l, ∀ model, ∀ k ≤ n, run (write C l) model k = run C' model k := by
  classical
  let places : Set (List Event) := path C' '' {os | os.length ≤ n}
  have few : places.Finite := (few_short_lists n).image _
  let D : Configuration Event Input Output := (fun h => if h ∈ places then C'.1 h else C.1 h, fun h o => if h ∈ places then C'.2 h o else C.2 h o)
  obtain ⟨l, hl⟩ := the_two_changes_are_enough C D (few.subset fun h differ => by by_contra out; exact differ (by simp [D, out]))
    ((Set.finite_iUnion fun o : Output => few.image (·, o)).subset fun p differ => Set.mem_iUnion.2 ⟨p.2, p.1, by by_contra out; exact differ (by simp [D, out]), rfl⟩)
  refine ⟨l, fun model k => ?_⟩
  rw [hl]
  induction k with
  | zero => exact fun _ => rfl
  | succ k ih =>
    intro small
    obtain ⟨os, length, same⟩ := every_run_is_a_path C' model k
    have here : run C' model k ∈ places := ⟨os, by show os.length ≤ n; omega, same.symm⟩
    simp only [run, ih (by omega)]
    simp only [D, here, ite_true]

end Primitives

#print axioms Primitives.every_property_follows_from_the_two
#print axioms Primitives.neither_follows_from_the_other
#print axioms Primitives.how_it_is_written_is_no_property
#print axioms Primitives.questions_change_no_consequence
#print axioms Primitives.consequences_change_no_question
#print axioms Primitives.the_two_changes_are_enough
#print axioms Primitives.finitely_many_changes_for_work_that_ends
