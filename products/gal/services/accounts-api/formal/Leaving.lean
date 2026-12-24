/-
Whoever deletes everything finds nothing afterwards, also when a computer was sending at that moment. Written without looking at how accounts-api does it.
Check it with: lean Leaving.lean
-/

/-- One team: does its key count, how many reports are on their way, and how many are kept. -/
structure Now where
  key : Bool
  onTheWay : Nat
  kept : Nat

inductive Step | send | arrive | delete

/-- A report sets out only with a key that counts. Deleting waits for those that are on their way. -/
def step (n : Now) : Step → Now
  | .send => if n.key then { n with onTheWay := n.onTheWay + 1 } else n
  | .arrive => if n.onTheWay = 0 then n else { n with onTheWay := n.onTheWay - 1, kept := n.kept + 1 }
  | .delete => if n.onTheWay = 0 then { key := false, onTheWay := 0, kept := 0 } else n

/-- Nothing comes back, whatever happens after it, until somebody makes a new key. -/
theorem nothing_comes_back (n : Now) (h : n.onTheWay = 0) (after : List Step) :
    after.foldl step (step n .delete) = ⟨false, 0, 0⟩ := by
  have stays : ∀ s, step ⟨false, 0, 0⟩ s = ⟨false, 0, 0⟩ := by intro s; cases s <;> rfl
  have all : ∀ l : List Step, l.foldl step ⟨false, 0, 0⟩ = ⟨false, 0, 0⟩ := by
    intro l; induction l with
    | nil => rfl
    | cons s l ih => simp [stays, ih]
  simp [step, h, all]

/-- Who deletes without waiting. -/
def hasty (n : Now) : Now := { n with key := false, kept := 0 }

/-- Then a report that was on its way is there again. So the waiting isn't for nothing. -/
theorem without_waiting_it_comes_back : ∃ n : Now, (step (hasty n) .arrive).kept ≠ 0 :=
  ⟨⟨true, 1, 0⟩, by decide⟩

#print axioms nothing_comes_back
#print axioms without_waiting_it_comes_back
