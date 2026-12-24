/- An agent has to ask only when it is surprised. See README.md. Lean 4.36.0, no axioms of our own. -/

namespace Surprise

variable {Act Obs : Type} [DecidableEq Obs]

/-- What happened so far: each action, and what came back. -/
abbrev Past (Act Obs : Type) := List (Act × Obs)

-- What the model would do next after a past, or `none` at the end.
variable (next : Past Act Obs → Option Act)
-- What comes back in the world as it is.
variable (world : Past Act Obs → Act → Obs)
-- What the model expects to come back.
variable (guess : Past Act Obs → Act → Obs)

/-- The agent of today: one question for each action, and one for the end. Gives what happened, and the number of questions. -/
def stepwise : Nat → Past Act Obs → Past Act Obs × Nat
  | 0, past => (past, 0)
  | n + 1, past => match next past with
    | none => (past, 1)
    | some a => let rest := stepwise n (past ++ [(a, world past a)]); (rest.1, rest.2 + 1)

/-- One answer that goes as far as the model can see: each action with what it expects to come back. -/
def plan : Nat → Past Act Obs → List (Act × Obs)
  | 0, _ => []
  | n + 1, past => match next past with
    | none => []
    | some a => (a, guess past a) :: plan n (past ++ [(a, guess past a)])

/-- The program carries out the list, and asks anew only when something else comes back than expected. Counts the questions after the first one. -/
def carried : Nat → Past Act Obs → List (Act × Obs) → Past Act Obs × Nat
  | 0, past, _ => (past, 0)
  | _ + 1, past, [] => (past, 0)
  | n + 1, past, (a, expected) :: rest =>
    let now := past ++ [(a, world past a)]
    if world past a = expected then carried n now rest
    else let after := carried n now (plan next guess n now); (after.1, after.2 + 1)

/-- How often something else comes back than the model expects, along the way that the agent of today would go. -/
def surprises : Nat → Past Act Obs → Nat
  | 0, _ => 0
  | n + 1, past => match next past with
    | none => 0
    | some a => surprises n (past ++ [(a, world past a)]) + if world past a = guess past a then 0 else 1

/-- **The same work, and one question for each surprise.** Whatever the model, the world and the request are. -/
theorem only_when_surprised (n : Nat) (past : Past Act Obs) :
    carried next world guess n past (plan next guess n past) = ((stepwise next world n past).1, surprises next world guess n past) := by
  induction n generalizing past with
  | zero => rfl
  | succ n ih =>
    cases h : next past with
    | none => simp [carried, plan, stepwise, surprises, h]
    | some a =>
      by_cases same : world past a = guess past a
      · have := ih (past ++ [(a, world past a)])
        simp only [plan, stepwise, surprises, h, carried, same, ite_true] at this ⊢
        simpa using this
      · have := ih (past ++ [(a, world past a)])
        simp only [plan, stepwise, surprises, h, carried, same, ite_false] at this ⊢
        rw [this]

/-- There are never more surprises than questions of the agent of today. So the new agent never asks more than once above it, and with its first question
counted, a request without a surprise takes one question, however many actions it has. -/
theorem never_more (n : Nat) (past : Past Act Obs) : surprises next world guess n past ≤ (stepwise next world n past).2 := by
  induction n generalizing past with
  | zero => exact Nat.le_refl 0
  | succ n ih =>
    cases h : next past with
    | none => simp [surprises, h]
    | some a =>
      have := ih (past ++ [(a, world past a)])
      simp only [surprises, stepwise, h]
      split <;> omega

/-- A model that is never wrong about what comes back is asked once. -/
theorem asked_once (n : Nat) (past : Past Act Obs) (right : ∀ p a, world p a = guess p a) : surprises next world guess n past = 0 := by
  induction n generalizing past with
  | zero => rfl
  | succ n ih => cases h : next past <;> simp [surprises, h, right, ih]

end Surprise

#print axioms Surprise.only_when_surprised
#print axioms Surprise.never_more
#print axioms Surprise.asked_once
