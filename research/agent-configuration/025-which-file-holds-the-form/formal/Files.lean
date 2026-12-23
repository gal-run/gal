/-! What the format of a file can and can't change. Plain Lean 4, no library. -/

/-- A format writes a configuration as a text and reads a text. `none`: it refuses. -/
structure Format (Text Config : Type) where
  write : Config → Text
  read : Text → Option Config
  holds : ∀ c, read (write c) = some c

/-- To move a configuration into another format and back loses nothing. So the format isn't a part of what a configuration is. -/
theorem moving_loses_nothing {T U C : Type} (a : Format T C) (b : Format U C) (t : T) (c : C) (h : a.read t = some c) :
    b.read (b.write c) = a.read t := by rw [b.holds, h]

/-- Whatever an agent does with a configuration, it does the same with every file that holds it. -/
theorem the_file_is_no_matter {T U C R : Type} (a : Format T C) (b : Format U C) (agent : C → R) (t : T) (u : U)
    (h : a.read t = b.read u) : (a.read t).map agent = (b.read u).map agent := by rw [h]

/-- A cut of a text: a beginning of it that isn't all of it. -/
def Cut {A : Type} (short long : List A) : Prop := ∃ rest, rest ≠ [] ∧ long = short ++ rest

/-- A reader sees every cut if it refuses all of them. -/
def SeesCuts {A C : Type} (read : List A → Option C) : Prop := ∀ short long, Cut short long → (read long).isSome → read short = none

/-- A reader sees every cut exactly when no text that it takes is the beginning of another that it takes. -/
theorem sees_cuts_iff {A C : Type} (read : List A → Option C) :
    SeesCuts read ↔ ¬ ∃ short long, Cut short long ∧ (read short).isSome ∧ (read long).isSome := by
  constructor
  · rintro h ⟨s, l, hc, hs, hl⟩
    rw [h s l hc hl] at hs; cases hs
  · intro h s l hc hl
    cases hs : read s with
    | none => rfl
    | some c => exact absurd ⟨s, l, hc, by rw [hs]; rfl, hl⟩ h

/-- If one file can simply follow another, as items do in TOML, a reader can't see every cut: the first half of such a file is a good file with fewer rules. -/
theorem what_can_follow_hides_a_cut {A C : Type} (read : List A → Option C) (follow : ∀ s t, (read s).isSome → (read t).isSome → (read (s ++ t)).isSome)
    (t : List A) (some : t ≠ []) (good : (read t).isSome) : ¬ SeesCuts read :=
  fun h => (sees_cuts_iff read).1 h ⟨t, t ++ t, ⟨t, some, rfl⟩, good, follow t t good good⟩

/-- The added rule: the last line, and no other, is the mark. -/
def marked {A C : Type} [DecidableEq A] (mark : A) (read : List A → Option C) (t : List A) : Option C :=
  if t.getLast? = some mark ∧ mark ∉ t.dropLast then read t.dropLast else none

/-- With the mark every cut is seen, whatever the format. -/
theorem a_mark_shows_every_cut {A C : Type} [DecidableEq A] (mark : A) (read : List A → Option C) : SeesCuts (marked mark read) := by
  rintro s l ⟨rest, hr, rfl⟩ hl
  unfold marked at hl ⊢
  split at hl
  · rename_i h
    rw [ite_eq_right]
    rintro ⟨hs, _⟩
    apply h.2
    rw [List.dropLast_append_of_ne_nil hr]
    exact List.mem_append_left _ (List.mem_of_getLast? hs)
  · cases hl

/-- The mark costs nothing: a file that was good stays good, with the same items. -/
theorem the_mark_changes_nothing {A C : Type} [DecidableEq A] (mark : A) (read : List A → Option C) (t : List A) (h : mark ∉ t) :
    marked mark read (t ++ [mark]) = read t := by
  unfold marked; simp [h]

/-- Guidance first, then controls: the items of a file, sorted into its two halves. -/
def halves {I : Type} (control : I → Bool) (items : List I) : List I := items.filter (fun i => !control i) ++ items.filter control

/-- The loop of study 024 takes its items kind by kind: those that say, those that decide on an action, and so on. If all items of a kind are on the same side, sorting changes none of these lists, wherever the line runs. -/
theorem two_halves_lose_nothing {I : Type} (control kind : I → Bool) (side : Bool) (same : ∀ i, kind i = true → control i = side) (items : List I) :
    (halves control items).filter kind = items.filter kind := by
  induction items with
  | nil => rfl
  | cons i rest ih =>
    simp only [halves, List.filter_append] at ih ⊢
    cases k : kind i with
    | false => cases c : control i <;> simpa [c, k] using ih
    | true =>
      have c := same i k
      cases side with
      | false => simpa [c, k] using ih
      | true =>
        have none : ∀ l : List I, (l.filter fun j => !control j).filter kind = [] := fun l => by
          simp only [List.filter_filter, List.filter_eq_nil_iff, Bool.and_eq_true, not_and]
          intro j _ kj; simp [same j kj]
        rw [none] at ih ⊢
        simpa [c, k] using ih

/-- To name the half shows a lost part: if the reader refuses an item under the wrong name, an item that has lost what makes it a control is refused. -/
theorem a_named_half_shows_the_loss {I : Type} (control : I → Bool) (named : Bool) (whole lost : I) (was : control whole = named) (changed : control lost ≠ control whole) :
    control lost ≠ named := fun h => changed (h.trans was.symm)

#print axioms moving_loses_nothing
#print axioms the_file_is_no_matter
#print axioms sees_cuts_iff
#print axioms what_can_follow_hides_a_cut
#print axioms a_mark_shows_every_cut
#print axioms the_mark_changes_nothing
#print axioms two_halves_lose_nothing
#print axioms a_named_half_shows_the_loss
