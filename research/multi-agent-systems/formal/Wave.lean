-- A proposal is provisional until the host accepts the entire set.
-- The allocator supplies a set costing no more than the available budget.
namespace Wave

def result (compatible : Bool) (budget count cost : Nat) : Nat × Nat :=
  if compatible && count != 0 then (count, budget - cost) else (0, budget)

theorem refusal (budget count cost : Nat) :
    result false budget count cost = (0, budget) := by simp [result]

theorem empty (b : Bool) (budget cost : Nat) :
    result b budget 0 cost = (0, budget) := by simp [result]

theorem admitted (budget count cost : Nat) (nonempty : 0 < count) (fits : cost ≤ budget) :
    (result true budget count cost).1 = count ∧
    (result true budget count cost).2 + cost = budget := by
  simp [result, Nat.ne_of_gt nonempty, Nat.sub_add_cancel fits]

theorem bounded (b : Bool) (budget count cost : Nat) :
    (result b budget count cost).2 ≤ budget := by
  unfold result
  split <;> simp

#print axioms refusal
#print axioms empty
#print axioms admitted
#print axioms bounded

-- Ordered, equally priced tasks provide an independent closed form for the test.
def examples : IO Unit := do
  for b in [false, true] do
    for tasks in [:6] do
      for places in [:6] do
        for price in [1:4] do
          for budget in [:12] do
            let n := min tasks (min places (budget / price))
            let (count, balance) := result b budget n (n * price)
            IO.println s!"wave {b.toNat} {tasks} {places} {price} {budget} {count} {balance}"
#eval examples
end Wave
