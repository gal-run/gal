namespace PublicMain

def plan (included ahead sameTree : Bool) : String :=
  if included then "included" else if sameTree then "inspect"
  else if ahead then "reuse" else "combine"

theorem openButPresent (a t : Bool) : plan true a t = "included" := rfl
theorem equalContents (a : Bool) : plan false a true = "inspect" := rfl
theorem exactReuse : plan false true false = "reuse" := rfl
theorem diverged : plan false false false = "combine" := rfl

def ready (stable eligible held reviewed capacity checked intact : Bool) : Bool :=
  if held then false else stable && eligible && reviewed && capacity && checked && intact

theorem conditions (s e h r c t i : Bool) :
    ready s e h r c t i = true ↔
    s=true ∧ e=true ∧ h=false ∧ r=true ∧ c=true ∧ t=true ∧ i=true := by
  cases h <;> simp [ready, and_assoc]
theorem stale (e h r c t i : Bool) : ready false e h r c t i = false := by cases h <;> rfl
theorem hold (s e r c t i : Bool) : ready s e true r c t i = false := rfl
theorem review (s e h c t i : Bool) : ready s e h false c t i = false := by
  cases h <;> simp [ready]
theorem capacity (s e h r t i : Bool) : ready s e h r false t i = false := by
  cases h <;> simp [ready]
theorem damaged (s e h r c t : Bool) : ready s e h r c t false = false := by
  cases h <;> simp [ready]

def slot (occupied same : Bool) : String :=
  if occupied then if same then "existing" else "busy" else "create"

theorem serialized (same : Bool) : slot true same ≠ "create" := by
  cases same <;> decide
theorem repeatIdentical : slot true true = "existing" := rfl

/- Each exact flag includes object identity and tree identity. -/
def copies (stable authority mirror includedA includedM : Bool) : String :=
  if !stable then "moved" else
  if authority && mirror then "exact" else
  if (authority || includedA) && (mirror || includedM) then "included" else
  if authority || includedA then "pending" else "unconfirmed"

theorem exactBoth (s a m x y : Bool) :
    copies s a m x y = "exact" ↔ s=true ∧ a=true ∧ m=true := by
  cases s <;> cases a <;> cases m <;> cases x <;> cases y <;> decide
theorem lag : copies true true false true false = "pending" := rfl
theorem later : copies true false false true true = "included" := rfl
theorem drift (a m x y : Bool) : copies false a m x y = "moved" := rfl

#print axioms openButPresent
#print axioms equalContents
#print axioms exactReuse
#print axioms diverged
#print axioms conditions
#print axioms stale
#print axioms hold
#print axioms review
#print axioms capacity
#print axioms damaged
#print axioms serialized
#print axioms repeatIdentical
#print axioms exactBoth
#print axioms lag
#print axioms later
#print axioms drift
end PublicMain

def main : IO Unit := do
  for n in [:8] do
    let b := fun j => Nat.testBit n j
    IO.println s!"plan {n} {PublicMain.plan (b 0) (b 1) (b 2)}"
  for n in [:128] do
    let b := fun j => Nat.testBit n j
    IO.println s!"ready {n} {PublicMain.ready (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6)}"
  for n in [:4] do
    let b := fun j => Nat.testBit n j
    IO.println s!"slot {n} {PublicMain.slot (b 0) (b 1)}"
  for n in [:32] do
    let b := fun j => Nat.testBit n j
    IO.println s!"copies {n} {PublicMain.copies (b 0) (b 1) (b 2) (b 3) (b 4)}"
