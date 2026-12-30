-- Source numbers stand for distinct trusted channel and machine-label pairs.
-- Delivery is serialized within a team. Zero is reserved for GitHub.
def store (state : Nat → Nat) (id revision atId : Nat) : Nat :=
  if atId = id then revision else state atId

theorem same (s : Nat → Nat) (a r : Nat) : store s a r a = r := by simp [store]
theorem distinct (s : Nat → Nat) (a b r : Nat) (h : a ≠ b) :
    store s a r b = s b := by simp [store, Ne.symm h]
theorem commute (s : Nat → Nat) (a b r t : Nat) (h : a ≠ b) :
    store (store s a r) b t = store (store s b t) a r := by
  funext i
  by_cases m : i = a
  · subst i
    simp [store,h]
  · simp [store,m]
theorem removeRepository (s : Nat → Nat) (a : Nat) (h : a ≠ 0) :
    store s 0 0 a = s a := by simp [store,h]

#print axioms same
#print axioms distinct
#print axioms commute
#print axioms removeRepository

def main : IO Unit := do
  for a in [0,1,2] do
    for b in [0,1,2] do
      let result := store (store (fun _ => 0) a 1) b 2
      for i in [0,1,2] do
        IO.println s!"report {a} {b} {i} {result i} {store result 0 0 i}"
