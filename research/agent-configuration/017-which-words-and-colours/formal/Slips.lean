/-!
# One slip never runs another command (need N3)

A slip is one letter more, one less, one changed, or two neighbours swapped. The letters can be any characters, and the slip can be anywhere in the word, so this covers every
possible slip and not a sample of them.
-/

inductive Slip : List Char → List Char → Prop
  | more (l r : List Char) (c : Char) : Slip (l ++ r) (l ++ c :: r)
  | less (l r : List Char) (c : Char) : Slip (l ++ c :: r) (l ++ r)
  | other (l r : List Char) (c d : Char) : Slip (l ++ c :: r) (l ++ d :: r)
  | swap (l r : List Char) (c d : Char) : Slip (l ++ c :: d :: r) (l ++ d :: c :: r)

/-- In how many places two words of the same length differ. -/
def places : List Char → List Char → Nat
  | a :: as, b :: bs => (if a = b then 0 else 1) + places as bs
  | _, _ => 0

theorem places_same (r : List Char) : places r r = 0 := by
  induction r with
  | nil => rfl
  | cons _ _ ih => simp [places, ih]

theorem places_after (l x y : List Char) : places (l ++ x) (l ++ y) = places x y := by
  induction l with
  | nil => rfl
  | cons _ _ ih => simp [places, ih]

/-- What every slip leaves true. -/
theorem slip_is_near {a b : List Char} (h : Slip a b) :
    a.Sublist b ∨ b.Sublist a ∨ (a.length = b.length ∧ places a b ≤ 2) := by
  cases h with
  | more l r c => exact Or.inl (List.Sublist.append_left (List.sublist_cons_self c r) l)
  | less l r c => exact Or.inr (Or.inl (List.Sublist.append_left (List.sublist_cons_self c r) l))
  | other l r c d =>
    refine Or.inr (Or.inr ⟨by simp, ?_⟩)
    rw [places_after]; simp only [places, places_same]; split <;> omega
  | swap l r c d =>
    refine Or.inr (Or.inr ⟨by simp, ?_⟩)
    rw [places_after]; simp only [places, places_same]; split <;> split <;> omega

def commands : List (List Char) := ["scan".toList, "apply".toList, "send".toList, "follow".toList]

/-- No slip in the name of one command gives the name of another one. -/
theorem no_slip_runs_another_command : ∀ a ∈ commands, ∀ b ∈ commands, a ≠ b → ¬ Slip a b := by
  have far : ∀ a ∈ commands, ∀ b ∈ commands, a ≠ b →
      ¬ (a.Sublist b ∨ b.Sublist a ∨ (a.length = b.length ∧ places a b ≤ 2)) := by decide
  exact fun a ha b hb ne h => far a ha b hb ne (slip_is_near h)

/-- The rule can fail: with `scan` and `span` it would. -/
theorem the_rule_can_fail : Slip "scan".toList "span".toList := Slip.other ['s'] ['a', 'n'] 'c' 'p'

#print axioms no_slip_runs_another_command
