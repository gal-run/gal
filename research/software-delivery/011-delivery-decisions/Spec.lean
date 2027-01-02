namespace Delivery

inductive Mode where | off | auto | review deriving DecidableEq, Repr
inductive Receipt where | absent | unknown | applied deriving DecidableEq, Repr
inductive Outcome where | blocked | review | ready | reconcile | recorded
  deriving DecidableEq, Repr

def decideStep (m : Mode) (r : Receipt) (eligible guarded approved : Bool) : Outcome :=
  match r with
  | .unknown => .reconcile
  | .applied => .recorded
  | .absent =>
    if m = .off ∨ eligible = false then .blocked
    else if (m = .review ∨ guarded = true) ∧ approved = false then .review
    else .ready

theorem readyIff (m : Mode) (r : Receipt) (e g a : Bool) :
    decideStep m r e g a = .ready ↔
    r = .absent ∧ m ≠ .off ∧ e = true ∧
    ((m = .review ∨ g = true) → a = true) := by
  cases r <;> cases m <;> cases e <;> cases g <;> cases a <;> decide

theorem reviewCannotEnable (r : Receipt) (e g : Bool) :
    decideStep .off r e g true ≠ .ready := by
  intro h
  exact ((readyIff ..).mp h).2.1 rfl

theorem protectedReview (m : Mode) (r : Receipt) (e : Bool) :
    decideStep m r e true false ≠ .ready := by
  intro h
  cases ((readyIff ..).mp h).2.2.2 (Or.inr rfl)

theorem noRetry (m : Mode) (e g a : Bool) :
    decideStep m .unknown e g a = .reconcile ∧
    decideStep m .applied e g a = .recorded := by
  exact ⟨rfl, rfl⟩

inductive Health where | pending | good | bad deriving DecidableEq
inductive Route where | forward | waitForData | reverse deriving DecidableEq

def route (late : Bool) (h : Health) : Route :=
  if !late then .forward else
  match h with
  | .good => .forward
  | .bad => .reverse
  | .pending => .waitForData

theorem reverseIff (l : Bool) (h : Health) :
    route l h = .reverse ↔ l = true ∧ h = .bad := by
  cases l <;> cases h <;> decide

theorem pendingStops : route true .pending = .waitForData := rfl

def accepts (v : Outcome) (expected observed : Nat) (retire : Bool) : Bool :=
  decide (v = .ready ∧ expected = observed ∧ retire = false)

theorem eligibilityOnly (v : Outcome) (n k : Nat) : accepts v n k true = false := by
  simp [accepts]

theorem changed (v : Outcome) (n k : Nat) (b : Bool) (h : n ≠ k) :
    accepts v n k b = false := by simp [accepts, h]

def consume (v : Outcome) (n k : Nat) (b : Bool) : Nat :=
  if accepts v n k b then k + 1 else k

theorem oneWinner (v w : Outcome) (n k : Nat) (b c : Bool)
    (first : accepts v n k b = true) :
    accepts w n (consume v n k b) c = false := by
  have eq := (of_decide_eq_true first).2.1
  unfold consume
  rw [ite_eq_left first]
  exact changed _ _ _ _ (by omega)

def table : List String :=
  [("off",Mode.off), ("auto",Mode.auto), ("review",Mode.review)].flatMap fun (mode, m) =>
  [("absent",Receipt.absent), ("unknown",Receipt.unknown), ("applied",Receipt.applied)].flatMap fun (receipt, r) =>
  [false,true].flatMap fun e =>
  [false,true].flatMap fun g =>
  [false,true].map fun a =>
  let verdict := match decideStep m r e g a with
    | .blocked => "blocked" | .review => "review" | .ready => "ready"
    | .reconcile => "reconcile" | .recorded => "recorded"
  String.intercalate " " [mode, receipt, toString e, toString g, toString a, verdict]

#print axioms readyIff
#print axioms reviewCannotEnable
#print axioms protectedReview
#print axioms noRetry
#print axioms reverseIff
#print axioms pendingStops
#print axioms eligibilityOnly
#print axioms changed
#print axioms oneWinner
#eval IO.println (String.intercalate "\n" table)
end Delivery
