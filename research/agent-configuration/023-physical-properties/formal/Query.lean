import Mathlib.Logic.Function.Basic

/-! Why the query is the primitive. A model is anything that answers: a function from questions to answers. For the program
around it, it is what Turing called an oracle in 1939: it can be asked, and nobody looks inside. -/

namespace Query

variable {X Y A : Type}

/-- What can be made with one operation: `query` takes a question and what follows from each answer. `done` ends it. -/
inductive Asking (X Y A : Type) where
  | done : A → Asking X Y A
  | query : X → (Y → Asking X Y A) → Asking X Y A

/-- What comes of it with a model. -/
def Asking.run (model : X → Y) : Asking X Y A → A
  | .done a => a
  | .query x k => (k (model x)).run model

/-- The questions that this model is asked. -/
def Asking.asked (model : X → Y) : Asking X Y A → List X
  | .done _ => []
  | .query x k => x :: (k (model x)).asked model

/-- It is enough. Whatever is done with a model by looking at finitely many of its answers can be done with `query` alone. -/
theorem everything_with_a_model_is_queries [DecidableEq X] [Nonempty Y] (looks : List X) (f : (X → Y) → A)
    (enough : ∀ m m' : X → Y, (∀ x ∈ looks, m x = m' x) → f m = f m') : ∃ p : Asking X Y A, ∀ m, p.run m = f m := by
  induction looks generalizing f with
  | nil => exact ⟨.done (f fun _ => Classical.arbitrary Y), fun m => enough _ _ (by simp)⟩
  | cons x rest next =>
    have each : ∀ y, ∃ p : Asking X Y A, ∀ m, p.run m = f (Function.update m x y) := fun y =>
      next (fun m => f (Function.update m x y)) fun m m' same => enough _ _ fun z hz => by
        by_cases e : z = x
        · subst e; simp
        · simp [Function.update_of_ne e, same z ((List.mem_cons.mp hz).resolve_left e)]
    exact ⟨.query x fun y => (each y).choose, fun m => by
      rw [Asking.run, (each (m x)).choose_spec m, Function.update_eq_self]⟩

/-- Nothing else about the model counts. Two models that give the same answers to what is asked lead to the same result. -/
theorem only_the_answers_count (p : Asking X Y A) (m m' : X → Y) (same : ∀ x ∈ p.asked m, m x = m' x) : p.run m = p.run m' := by
  induction p with
  | done a => rfl
  | query x k next =>
    have e : m x = m' x := same x (by simp [Asking.asked])
    have := next (m x) fun z hz => same z (by simp [Asking.asked, hz])
    simpa [Asking.run, ← e] using this

/-- It can't be left out. Without a query, no model makes any difference. -/
theorem without_a_query_no_model_counts (a : A) (m m' : X → Y) : (Asking.done a : Asking X Y A).run m = (Asking.done a : Asking X Y A).run m' := rfl

/-- And it can't be built from what doesn't ask: if a question has two possible answers, no fixed result is its answer for every model. -/
theorem a_query_is_not_built_from_others (x : X) (y y' : Y) (two : y ≠ y') : ¬ ∃ p : Asking X Y Y, (∀ m, p.asked m = []) ∧ ∀ m, p.run m = m x := by
  rintro ⟨p, silent, right⟩
  exact two (by rw [← right fun _ => y, only_the_answers_count p _ (fun _ => y') (by simp [silent]), right])

/-- It has two places and no third: two queries that do the same with every model have the same consequences, for every answer. -/
theorem the_second_place_is_determined (x x' : X) (k k' : Y → A) (same : ∀ m : X → Y, k (m x) = k' (m x')) : k = k' :=
  funext fun y => same fun _ => y

/-- And the same question, if the answer matters. -/
theorem the_first_place_is_determined [DecidableEq X] (x x' : X) (k k' : Y → A) (same : ∀ m : X → Y, k (m x) = k' (m x')) (y y' : Y) (matters : k y ≠ k y') : x = x' := by
  by_contra e
  have h := same (Function.update (fun _ => y') x y)
  rw [Function.update_self, Function.update_of_ne (Ne.symm e), ← the_second_place_is_determined x x' k k' same] at h
  exact matters h

end Query

#print axioms Query.everything_with_a_model_is_queries
#print axioms Query.only_the_answers_count
#print axioms Query.without_a_query_no_model_counts
#print axioms Query.a_query_is_not_built_from_others
#print axioms Query.the_second_place_is_determined
#print axioms Query.the_first_place_is_determined
