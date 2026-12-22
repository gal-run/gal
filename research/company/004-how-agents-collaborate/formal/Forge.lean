/-!
# What a list-and-patch forge refuses (study 004, hypothesis H7)

A model of the parts of the kernel's way of working that H7 names:

* (a) an archive that only grows: message identifiers are unique and every reply is to an older message that is already there;
* (b) a series is applied to a tree only after a party other than its author has recorded a review of it, and a maintainer of
  every area it touches has accepted it;
* (c) a sign-off is accepted only from a registered human, never from an agent (the kernel's rule as read on 20 December 2026);
* (d) a subsystem tree merges into the integration tree only while the window is open;
* (e) every entry of the integration tree names a responsible maintainer of an area the entry touched.

The model says what a forge must refuse. It does not say that the kernel's practice is good, and it does not model email.
-/

inductive Party where
  | human (n : Nat)
  | agent (n : Nat)
  deriving DecidableEq, Repr

/-! ## (a) The archive -/

structure Msg where
  id : Nat
  parent : Option Nat
  author : Party
  deriving DecidableEq, Repr

abbrev Archive := List Msg

def Archive.ids (a : Archive) : List Nat := a.map Msg.id

/-- Posting adds a message in front of the record. It is refused if the identifier is taken, or if the message replies to one
that is not already archived or is not older. -/
def post (a : Archive) (m : Msg) : Option Archive :=
  if m.id ∈ a.ids then none
  else match m.parent with
    | none => some (m :: a)
    | some p => if p ∈ a.ids ∧ p < m.id then some (m :: a) else none

/-- What an archive must satisfy: identifiers are unique, and every reply is to an older message that is archived. -/
def Good (a : Archive) : Prop :=
  a.ids.Nodup ∧ ∀ m ∈ a, ∀ p, m.parent = some p → p ∈ a.ids ∧ p < m.id

theorem post_result (a a' : Archive) (m : Msg) (h : post a m = some a') :
    a' = m :: a ∧ m.id ∉ a.ids ∧ ∀ p, m.parent = some p → p ∈ a.ids ∧ p < m.id := by
  unfold post at h
  by_cases hid : m.id ∈ a.ids
  · simp [hid] at h
  · simp only [hid, ite_false] at h
    cases hp : m.parent with
    | none => simp [hp] at h; exact ⟨h.symm, hid, by simp⟩
    | some p =>
      simp only [hp] at h
      by_cases hc : p ∈ a.ids ∧ p < m.id
      · simp only [hc, and_self, ite_true, Option.some.injEq] at h
        refine ⟨h.symm, hid, ?_⟩
        intro q hq
        cases hq
        exact hc
      · simp [hc] at h

theorem post_keeps_every_message (a a' : Archive) (m : Msg) (h : post a m = some a') : ∀ x ∈ a, x ∈ a' := by
  intro x hx
  rw [(post_result a a' m h).1]
  exact List.mem_cons_of_mem _ hx

theorem post_preserves_good (a a' : Archive) (m : Msg) (hg : Good a) (h : post a m = some a') : Good a' := by
  obtain ⟨rfl, hnew, hpar⟩ := post_result a a' m h
  refine ⟨?_, ?_⟩
  · simp only [Archive.ids, List.map_cons, List.nodup_cons]
    exact ⟨hnew, hg.1⟩
  · intro x hx p hp
    rcases List.mem_cons.1 hx with rfl | hx
    · have := hpar p hp
      exact ⟨by simp only [Archive.ids, List.map_cons]; exact List.mem_cons_of_mem _ this.1, this.2⟩
    · have := hg.2 x hx p hp
      exact ⟨by simp only [Archive.ids, List.map_cons]; exact List.mem_cons_of_mem _ this.1, this.2⟩

/-- A reply is always to an older message, so no thread loops back on itself. -/
theorem good_replies_are_older (a : Archive) (hg : Good a) (m : Msg) (hm : m ∈ a) (p : Nat) (hp : m.parent = some p) :
    p < m.id := (hg.2 m hm p hp).2

/-! ## (b) Applying a series, and (e) who answers for it -/

structure Series where
  id : Nat
  author : Party
  areas : List Nat
  deriving Repr

structure Entry where
  series : Nat
  author : Party
  acceptedBy : Party
  deriving Repr

/-- The record the archive yields: reviews `(series, reviewer)` and acceptances `(series, area, maintainer)`. -/
structure Record where
  reviews : List (Nat × Party)
  accepts : List (Nat × Nat × Party)

/-- Who maintains each area: the table behind the MAINTAINERS file. -/
abbrev Maintainers := Nat → List Party

def reviewedByOther (rec : Record) (s : Series) : Bool :=
  rec.reviews.any fun x => x.1 == s.id && x.2 != s.author

/-- The first maintainer of the area who has accepted the series, if any. -/
def acceptedInArea (mt : Maintainers) (rec : Record) (s : Series) (area : Nat) : Option Party :=
  (mt area).find? fun m => rec.accepts.any fun x => x.1 == s.id && x.2.1 == area && x.2.2 == m

/-- An accepting maintainer for every area, in order; none if any area has none. -/
def acceptors (mt : Maintainers) (rec : Record) (s : Series) : List Nat → Option (List Party)
  | [] => some []
  | a :: as =>
    match acceptedInArea mt rec s a, acceptors mt rec s as with
    | some m, some ms => some (m :: ms)
    | _, _ => none

/-- The series joins the tree, entered under the first accepting maintainer. A series that touches no area is refused. -/
def applySeries (mt : Maintainers) (rec : Record) (tree : List Entry) (s : Series) : Option (List Entry) :=
  if reviewedByOther rec s then
    match acceptors mt rec s s.areas with
    | some (m :: _) => some ({ series := s.id, author := s.author, acceptedBy := m } :: tree)
    | _ => none
  else none

theorem reviewedByOther_sound (rec : Record) (s : Series) (h : reviewedByOther rec s = true) :
    ∃ r, (s.id, r) ∈ rec.reviews ∧ r ≠ s.author := by
  unfold reviewedByOther at h
  rw [List.any_eq_true] at h
  obtain ⟨x, hx, hxx⟩ := h
  simp only [Bool.and_eq_true, beq_iff_eq, bne_iff_ne, ne_eq] at hxx
  refine ⟨x.2, ?_, hxx.2⟩
  have : x = (s.id, x.2) := Prod.ext hxx.1 rfl
  rw [← this]; exact hx

theorem acceptedInArea_sound (mt : Maintainers) (rec : Record) (s : Series) (area : Nat) (m : Party)
    (h : acceptedInArea mt rec s area = some m) : m ∈ mt area ∧ (s.id, area, m) ∈ rec.accepts := by
  unfold acceptedInArea at h
  have hm := List.mem_of_find?_eq_some h
  have hp := List.find?_some h
  refine ⟨hm, ?_⟩
  rw [List.any_eq_true] at hp
  obtain ⟨x, hx, hxx⟩ := hp
  simp only [Bool.and_eq_true, beq_iff_eq] at hxx
  obtain ⟨⟨h1, h2⟩, h3⟩ := hxx
  have : x = (s.id, area, m) := Prod.ext h1 (Prod.ext h2 h3)
  rw [← this]; exact hx

theorem acceptors_sound (mt : Maintainers) (rec : Record) (s : Series) :
    ∀ (l : List Nat) (ms : List Party), acceptors mt rec s l = some ms →
      ∀ a ∈ l, ∃ m, m ∈ mt a ∧ (s.id, a, m) ∈ rec.accepts := by
  intro l
  induction l with
  | nil => intro ms _ a ha; simp at ha
  | cons x xs ih =>
    intro ms h a ha
    unfold acceptors at h
    cases hx : acceptedInArea mt rec s x with
    | none => simp [hx] at h
    | some m =>
      cases hr : acceptors mt rec s xs with
      | none => simp [hx, hr] at h
      | some ms' =>
        rcases List.mem_cons.1 ha with rfl | ha
        · exact ⟨m, acceptedInArea_sound mt rec s a m hx⟩
        · exact ih ms' hr a ha

theorem acceptors_first (mt : Maintainers) (rec : Record) (s : Series) (x : Nat) (xs : List Nat) (m : Party) (ms : List Party)
    (h : acceptors mt rec s (x :: xs) = some (m :: ms)) : acceptedInArea mt rec s x = some m := by
  unfold acceptors at h
  cases hx : acceptedInArea mt rec s x with
  | none => simp [hx] at h
  | some m' =>
    cases hr : acceptors mt rec s xs with
    | none => simp [hx, hr] at h
    | some ms' => simp [hx, hr] at h; rw [h.1]

theorem apply_needs_independent_review (mt : Maintainers) (rec : Record) (tree t : List Entry) (s : Series)
    (h : applySeries mt rec tree s = some t) : ∃ r, (s.id, r) ∈ rec.reviews ∧ r ≠ s.author := by
  unfold applySeries at h
  by_cases hr : reviewedByOther rec s = true
  · exact reviewedByOther_sound rec s hr
  · simp [hr] at h

theorem apply_needs_acceptance_in_every_area (mt : Maintainers) (rec : Record) (tree t : List Entry) (s : Series)
    (h : applySeries mt rec tree s = some t) : ∀ a ∈ s.areas, ∃ m, m ∈ mt a ∧ (s.id, a, m) ∈ rec.accepts := by
  unfold applySeries at h
  by_cases hr : reviewedByOther rec s = true
  · simp only [hr, ite_true] at h
    cases hc : acceptors mt rec s s.areas with
    | none => simp [hc] at h
    | some ms =>
      exact acceptors_sound mt rec s s.areas ms hc
  · simp [hr] at h

/-- The entry a series makes is under a maintainer of one of the areas the series touches. -/
theorem apply_names_a_responsible_party (mt : Maintainers) (rec : Record) (tree t : List Entry) (s : Series)
    (h : applySeries mt rec tree s = some t) :
    ∃ e t', t = e :: t' ∧ e.series = s.id ∧ ∃ a ∈ s.areas, e.acceptedBy ∈ mt a ∧ (s.id, a, e.acceptedBy) ∈ rec.accepts := by
  unfold applySeries at h
  by_cases hr : reviewedByOther rec s = true
  · simp only [hr, ite_true] at h
    cases hc : acceptors mt rec s s.areas with
    | none => simp [hc] at h
    | some ms =>
      cases ms with
      | nil => simp [hc] at h
      | cons m ms' =>
        simp only [hc, Option.some.injEq] at h
        cases hA : s.areas with
        | nil => simp [hA, acceptors] at hc
        | cons x xs =>
          rw [hA] at hc
          have hfirst := acceptors_first mt rec s x xs m ms' hc
          refine ⟨{ series := s.id, author := s.author, acceptedBy := m }, tree, h.symm, rfl, x, ?_, ?_⟩
          · simp
          · exact acceptedInArea_sound mt rec s x m hfirst
  · simp [hr] at h

theorem apply_keeps_the_tree (mt : Maintainers) (rec : Record) (tree t : List Entry) (s : Series)
    (h : applySeries mt rec tree s = some t) : ∀ e ∈ tree, e ∈ t := by
  obtain ⟨e, t', rfl, _⟩ := apply_names_a_responsible_party mt rec tree t s h
  unfold applySeries at h
  by_cases hr : reviewedByOther rec s = true
  · simp only [hr, ite_true] at h
    cases hc : acceptors mt rec s s.areas with
    | none => simp [hc] at h
    | some ms =>
      cases ms with
      | nil => simp [hc] at h
      | cons m ms' =>
        simp only [hc, Option.some.injEq] at h
        have : t' = tree := by simpa using (List.cons.inj h).2.symm
        intro x hx; rw [this]; exact List.mem_cons_of_mem _ hx
  · simp [hr] at h

/-! ## (c) Sign-off -/

def registeredHuman (registered : List Nat) : Party → Bool
  | .human n => registered.contains n
  | .agent _ => false

def signoffsOk (registered : List Nat) (signers : List Party) : Bool := signers.all (registeredHuman registered)

theorem an_agent_never_signs (registered : List Nat) (n : Nat) : registeredHuman registered (.agent n) = false := rfl

theorem accepted_signoffs_are_registered_humans (registered : List Nat) (signers : List Party)
    (h : signoffsOk registered signers = true) : ∀ p ∈ signers, ∃ n, p = .human n ∧ n ∈ registered := by
  intro p hp
  have := List.all_eq_true.1 h p hp
  cases p with
  | human n => exact ⟨n, rfl, by simpa [registeredHuman] using this⟩
  | agent n => simp [registeredHuman] at this

theorem accepted_signoffs_have_no_agent (registered : List Nat) (signers : List Party)
    (h : signoffsOk registered signers = true) (n : Nat) : Party.agent n ∉ signers := by
  intro hn
  obtain ⟨m, hm, _⟩ := accepted_signoffs_are_registered_humans registered signers h _ hn
  cases hm

/-! ## (d) The window, and (e) responsibility across a merge -/

inductive Window where
  | opened
  | closed
  deriving DecidableEq, Repr

/-- A subsystem tree merges into the integration tree only while the window is open. -/
def mergeInto (w : Window) (integration subtree : List Entry) : Option (List Entry) :=
  match w with
  | .opened => some (subtree ++ integration)
  | .closed => none

theorem merge_refused_when_closed (integration subtree : List Entry) : mergeInto .closed integration subtree = none := rfl

theorem merge_only_while_open (w : Window) (integration subtree t : List Entry) (h : mergeInto w integration subtree = some t) :
    w = .opened := by
  cases w with
  | opened => rfl
  | closed => simp [mergeInto] at h

theorem merge_keeps_the_integration_tree (integration subtree t : List Entry) (h : mergeInto .opened integration subtree = some t) :
    ∀ e ∈ integration, e ∈ t := by
  simp only [mergeInto, Option.some.injEq] at h
  intro e he; rw [← h]; exact List.mem_append_right _ he

/-- Every entry names a maintainer of some area. -/
def Responsible (mt : Maintainers) (tree : List Entry) : Prop := ∀ e ∈ tree, ∃ a, e.acceptedBy ∈ mt a

theorem apply_preserves_responsible (mt : Maintainers) (rec : Record) (tree t : List Entry) (s : Series)
    (hr : Responsible mt tree) (h : applySeries mt rec tree s = some t) : Responsible mt t := by
  obtain ⟨e, t', rfl, _, a, _, hm, _⟩ := apply_names_a_responsible_party mt rec tree t s h
  have htree : t' = tree := by
    unfold applySeries at h
    by_cases hv : reviewedByOther rec s = true
    · simp only [hv, ite_true] at h
      cases hc : acceptors mt rec s s.areas with
      | none => simp [hc] at h
      | some ms =>
        cases ms with
        | nil => simp [hc] at h
        | cons m ms' =>
          simp only [hc, Option.some.injEq] at h
          simpa using (List.cons.inj h).2.symm
    · simp [hv] at h
  subst htree
  intro x hx
  rcases List.mem_cons.1 hx with rfl | hx
  · exact ⟨a, hm⟩
  · exact hr x hx

theorem merge_preserves_responsible (mt : Maintainers) (w : Window) (integration subtree t : List Entry)
    (hi : Responsible mt integration) (hs : Responsible mt subtree) (h : mergeInto w integration subtree = some t) :
    Responsible mt t := by
  cases w with
  | closed => simp [mergeInto] at h
  | opened =>
    simp only [mergeInto, Option.some.injEq] at h
    subst h
    intro e he
    rcases List.mem_append.1 he with he | he
    · exact hs e he
    · exact hi e he
