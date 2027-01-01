import Std

/- A role is true for the domain model and false for the application.
   A missing frame means either value is possible. Both roles may independently
   take either value. Ignore the conflict role under the narrower rule. -/
namespace Placement

def violates (strict write conflict : Bool) := write || (strict && conflict)

def fits (obs : Option Bool) (b : Bool) : Prop := obs = none ∨ obs = some b
instance (o : Option Bool) (b : Bool) : Decidable (fits o b) :=
  inferInstanceAs (Decidable (o = none ∨ o = some b))

def classify (strict : Bool) (w c : Option Bool) : Option Bool :=
  if w = some true ∨ (strict = true ∧ c = some true) then some true
  else if w = some false ∧ (strict = false ∨ c = some false) then some false
  else none

theorem sound (s : Bool) (w c : Option Bool) (a b result : Bool)
    (ha : fits w a) (hb : fits c b) (out : classify s w c = some result) :
    violates s a b = result := by
  revert ha hb out
  cases w <;> cases c <;> cases s <;>
    simp only [classify, violates, fits] <;> grind

/-- Every deferral has two possible completions with opposite answers. -/
theorem unresolved (s : Bool) (w c : Option Bool)
    (h : classify s w c = none) :
    (∃ a b : Bool, fits w a ∧ fits c b ∧ violates s a b = false) ∧
    (∃ a b : Bool, fits w a ∧ fits c b ∧ violates s a b = true) := by
  cases s <;> cases w <;> cases c <;>
    simp_all [classify, fits, violates] <;> grind

theorem complete (s w c : Bool) :
    classify s (some w) (some c) = some (violates s w c) := by
  cases s <;> cases w <;> cases c <;> decide

theorem policy_matters :
    classify true (some false) (some true) = some true ∧
    classify false (some false) (some true) = some false := by decide

/-- For a fixed observation group the smaller count is attainable and optimal. -/
def errors (clean bad : Nat) (flag : Bool) := if flag then clean else bad
theorem best_forced (clean bad : Nat) (flag : Bool) :
    errors clean bad (decide (clean ≤ bad)) = min clean bad ∧
    min clean bad ≤ errors clean bad flag := by
  cases flag <;> simp [errors] <;> split <;> omega

/-- A nonempty group that admits a zero-error forced answer has a single label. -/
theorem answerable (clean bad : Nat) :
    (∃ flag, errors clean bad flag = 0) ↔ (clean = 0 ∨ bad = 0) := by
  simp [Bool.exists_bool, errors, or_comm]

#print axioms sound
#print axioms unresolved
#print axioms complete
#print axioms policy_matters
#print axioms best_forced
#print axioms answerable

def mark (b : Option Bool) := match b with
  | some true => "M"
  | some false => "A"
  | none => "?"

#eval show IO Unit from do
  for strict in [false, true] do
    for w in [none, some false, some true] do
      for c in [none, some false, some true] do
        let r := match classify strict w c with
          | none => "defer"
          | some false => "clear"
          | some true => "flag"
        IO.println s!"case {if strict then "joint" else "write"} {mark w} {mark c} {r}"
end Placement
