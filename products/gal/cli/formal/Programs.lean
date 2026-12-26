/-
Signed rules can bring programs: what `gal` must do, written without looking at how it does it.

The signed rules hold each program that they name, byte for byte, and a computer puts each into a file of its own. Somebody can change such a file later.
What a program is, a computer only ever learns from the signed rules. Newer rules can come while sessions go on.

Check it with: lean Programs.lean
-/

abbrev Name := Nat
abbrev Bytes := List Nat
abbrev Program := Name × Bytes

/-- What a computer has. -/
structure Computer where
  /-- The programs that the signed rules bring, each with its bytes. -/
  brought : List Program
  /-- What lies in the files now. A file is named by the name and the sum of its program, and we take different bytes to have different sums.
  So the name of a file says which bytes belong there. -/
  file : Program → Option Bytes
  /-- Did the person say yes to programs? -/
  yes : Bool

inductive Answer | pass | hold
deriving DecidableEq

/-- Is every program that the rules bring still as it was signed? -/
def intact (c : Computer) : Bool := c.brought.all fun p => c.file p == some p.2

/-- What an action gets, and the end of the work: held if a program was changed, and else what the rules say. -/
def answer (c : Computer) (rules : Answer) : Answer := if intact c then rules else .hold

/-- What starts when a rule of these rules names a program. -/
def runs (c : Computer) (n : Name) : Option Bytes :=
  if intact c then (c.brought.find? fun p => p.1 == n).bind c.file else none

/-- Writing one program into its file. -/
def write (f : Program → Option Bytes) (p : Program) : Program → Option Bytes := fun q => if q = p then some p.2 else f q

/-- Newer rules: with programs only after a yes. Their programs are written, and then the rules take the place of the old ones. -/
def takes (c : Computer) (new : List Program) : Computer :=
  if new.isEmpty || c.yes then { c with brought := new, file := new.foldl write c.file } else c

/-- Nothing starts but what was signed, byte for byte. -/
theorem runs_only_signed (c : Computer) (n : Name) (b : Bytes) (h : runs c n = some b) : (n, b) ∈ c.brought := by
  unfold runs at h
  split at h
  · rename_i all
    cases found : c.brought.find? (fun p => p.1 == n) with
    | none => rw [found] at h; cases h
    | some p =>
      rw [found] at h
      have member : p ∈ c.brought := List.mem_of_find?_eq_some found
      have name : p.1 = n := by simpa using List.find?_some found
      have here : c.file p = some p.2 := by simpa using List.all_eq_true.mp all p member
      have bytes : p.2 = b := by
        simp only [Option.bind_some] at h
        exact Option.some.inj (here.symm.trans h)
      subst name bytes
      exact member
  · cases h

/-- One changed or missing program holds every action, and then none of the programs starts. -/
theorem changed_holds_all (c : Computer) (p : Program) (member : p ∈ c.brought) (changed : c.file p ≠ some p.2) (rules : Answer) :
    answer c rules = .hold ∧ ∀ n, runs c n = none := by
  have broken : intact c = false := by
    cases h : intact c with
    | false => rfl
    | true =>
      have here := List.all_eq_true.mp h p member
      exact absurd (by simpa using here) changed
  constructor
  · simp [answer, broken]
  · intro n
    simp [runs, broken]

/-- While every program is as signed, the rules decide as always: no action is held for nothing. -/
theorem intact_rules_decide (c : Computer) (h : intact c = true) (rules : Answer) : answer c rules = rules := by
  simp [answer, h]

/-- Without a yes, newer rules that bring programs change nothing. -/
theorem no_yes_no_programs (c : Computer) (new : List Program) (no : c.yes = false) (some_ : new ≠ []) : takes c new = c := by
  cases new with
  | nil => exact absurd rfl some_
  | cons a as => simp [takes, no]

/-- Once a program's file holds its bytes, no writing of programs changes that. -/
theorem written_stays (f : Program → Option Bytes) (q : Program) (h : f q = some q.2) (ps : List Program) :
    ps.foldl write f q = some q.2 := by
  induction ps generalizing f with
  | nil => exact h
  | cons p ps ih =>
    apply ih
    unfold write
    split
    · rename_i same; rw [same]
    · exact h

/-- However far the writing of newer programs has come, the rules that still count are intact: nothing is held because new ones are on their way. -/
theorem old_stays_intact (c : Computer) (h : intact c = true) (written : List Program) :
    intact { c with file := written.foldl write c.file } = true := by
  unfold intact at h ⊢
  rw [List.all_eq_true] at h ⊢
  intro p member
  have here : c.file p = some p.2 := by simpa using h p member
  simpa using written_stays c.file p here written

/-- Newer rules that are taken are intact. -/
theorem taken_is_intact (c : Computer) (new : List Program) (ok : (new.isEmpty || c.yes) = true) : intact (takes c new) = true := by
  have each : ∀ (ps : List Program) (f : Program → Option Bytes) (q : Program), q ∈ ps → ps.foldl write f q = some q.2 := by
    intro ps
    induction ps with
    | nil => intro f q member; cases member
    | cons p ps ih =>
      intro f q member
      cases member with
      | head => exact written_stays _ _ (by simp [write]) ps
      | tail _ later => exact ih _ q later
  simp only [takes, ok, ite_true, intact, List.all_eq_true]
  intro p member
  simpa using each new c.file p member
