import Std

namespace Routes

inductive Service where
  | own | hosted
  deriving Repr, DecidableEq

inductive Result where
  | skip | incomplete | preview | unavailable | submit (s : Service)
  deriving DecidableEq, Repr

def plan (enabled complete consent ready : Bool) (service : Service) : Result :=
  if !enabled then .skip else if !complete then .incomplete
  else if !consent then .preview else if !ready then .unavailable
  else .submit service

theorem chosen (e c a r : Bool) (s t : Service) :
    plan e c a r s = .submit t ↔ e ∧ c ∧ a ∧ r ∧ s = t := by
  cases e <;> cases c <;> cases a <;> cases r <;> simp [plan]

theorem refusal (s : Service) : plan true true true false s = .unavailable := by rfl
theorem missing (s : Service) : plan true false true true s = .incomplete := by rfl
theorem previewOnly (s : Service) : plan true true false true s = .preview := by rfl
theorem disabled (s : Service) : plan false true true true s = .skip := by rfl

-- Each entrant sees one atomic result for the same key. No lease is reclaimed.
def reserve (occupied : Bool) : Bool × Bool := (true, !occupied)

theorem oneWinner (taken : Bool) :
    (reserve (reserve taken).1).2 = false ∧ (reserve taken).2 = !taken := by
  exact ⟨rfl, rfl⟩

def visible (sameBase sameHead : Bool) := sameBase && sameHead
theorem sameRevision (b h : Bool) : visible b h = true ↔ b = true ∧ h = true := by
  simp [visible]

def fits (bytes : Nat) : Bool := decide (0 < bytes ∧ bytes ≤ 65536)
theorem limits : fits 0 = false ∧ fits 65536 = true ∧ fits 65537 = false := by decide

def word : Result → String
  | .skip => "skipped"
  | .incomplete => "insufficient"
  | .preview => "preview"
  | .unavailable => "unavailable"
  | .submit .own => "own"
  | .submit .hosted => "hosted"

#eval do
  for s in [Service.own, Service.hosted] do
    for e in [false,true] do
      for c in [false,true] do
        for a in [false,true] do
          for r in [false,true] do
            IO.println s!"route {word (.submit s)} {e} {c} {a} {r} {word (plan e c a r s)}"
  for n in [0, 65536, 65537] do IO.println s!"size {n} {fits n}"
  for b in [false,true] do
    for h in [false,true] do IO.println s!"view {b} {h} {visible b h}"
  IO.println s!"admit {(reserve false).2} {(reserve (reserve false).1).2}"
#print axioms chosen
#print axioms refusal
#print axioms missing
#print axioms previewOnly
#print axioms disabled
#print axioms oneWinner
#print axioms sameRevision
#print axioms limits
end Routes
