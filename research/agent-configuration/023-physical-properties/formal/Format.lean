import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod
import Mathlib.Logic.Encodable.Basic
/-
Can one form hold everything that will ever be configured? An item says when it applies, on what action, and what then happens.
`Properties.lean` shows that every harness is two functions of what happened so far. Here: a list of items can say every such function of a finite agent, no format can say everything, and a reader that
doesn't know a word can still be safe.
-/

/-! ## Items can say what every finite agent does -/

section Say
variable {Event Output Then Case : Type*}

/-- What a list of items says about a case: the first item that names it. -/
def tells [DecidableEq Case] (items : List (Case × Then)) (c : Case) : Option Then := (items.find? fun i => decide (i.1 = c)).map Prod.snd

theorem tells_of_mem [DecidableEq Case] (f : Case → Then) (cases : List Case) (c : Case) (h : c ∈ cases) : tells (cases.map fun x => (x, f x)) c = some (f c) := by
  induction cases with
  | nil => cases h
  | cons a as ih =>
    by_cases e : a = c
    · simp [tells, e]
    · have : c ∈ as := (List.mem_cons.1 h).resolve_left fun h => e h.symm
      simpa [tells, e] using ih this

/-- Every past of at most n events. -/
def pasts (events : List Event) : ℕ → List (List Event)
  | 0 => [[]]
  | n + 1 => [] :: (pasts events n).flatMap fun past => events.map fun e => e :: past

theorem mem_pasts (events : List Event) (all : ∀ e, e ∈ events) (n : ℕ) (past : List Event) (h : past.length ≤ n) : past ∈ pasts events n := by
  induction n generalizing past with
  | zero => simp [pasts, List.length_eq_zero_iff.1 (Nat.le_zero.1 h)]
  | succ n ih =>
    cases past with
    | nil => simp [pasts]
    | cons e past => simp only [pasts, List.mem_cons, List.mem_flatMap, List.mem_map]; exact Or.inr ⟨past, ih past (Nat.le_of_succ_le_succ h), e, all e, rfl⟩

/-- Guidance: for every agent with finitely many events and at most n steps there are items that say what goes in at every point. -/
theorem guidance_can_be_written [Fintype Event] [DecidableEq Event] (input : List Event → Then) (n : ℕ) : ∃ items : List (List Event × Then), ∀ past : List Event, past.length ≤ n → tells items past = some (input past) :=
  ⟨(pasts Finset.univ.toList n).map fun x => (x, input x), fun past h => tells_of_mem input _ past (mem_pasts _ (fun e => by simp) n past h)⟩

/-- Controls: and items that say what comes of every answer at every point. -/
theorem controls_can_be_written [Fintype Event] [Fintype Output] [DecidableEq Event] [DecidableEq Output] (effect : List Event → Output → Then) (n : ℕ) :
    ∃ items : List ((List Event × Output) × Then), ∀ (past : List Event) (o : Output), past.length ≤ n → tells items (past, o) = some (effect past o) := by
  refine ⟨((pasts Finset.univ.toList n).flatMap fun p => (Finset.univ : Finset Output).toList.map fun o => (p, o)).map fun x => (x, effect x.1 x.2), fun past o h => tells_of_mem (fun x => effect x.1 x.2) _ (past, o) ?_⟩
  simp only [List.mem_flatMap, List.mem_map]
  exact ⟨past, mem_pasts _ (fun e => by simp) n past h, o, by simp, rfl⟩

/-- "When" is needed. A rule that sees only the present action can't say "no network after a secret was read". -/
theorem when_is_needed : ∃ effect : List Bool → Unit → Bool, ¬ ∃ blind : Unit → Bool, ∀ past o, effect past o = blind o :=
  ⟨fun past _ => past.isEmpty, fun ⟨b, h⟩ => by have h₁ := h [] (); have h₂ := h [true] (); simp_all⟩

/-- "On" is needed. A rule that sees only the past can't allow one action and refuse another. -/
theorem on_is_needed : ∃ effect : List Unit → Bool → Bool, ¬ ∃ blind : List Unit → Bool, ∀ past o, effect past o = blind past :=
  ⟨fun _ o => o, fun ⟨b, h⟩ => by have h₁ := h [] true; have h₂ := h [] false; simp_all⟩

/-- No format says everything: with endlessly many possible actions, every format whose texts can be listed misses some rule, and the texts of every format can be listed. -/
theorem no_format_says_everything {Text : Type*} [Encodable Text] (means : Text → ℕ → Bool) : ∃ rule : ℕ → Bool, ∀ text, means text ≠ rule := by
  refine ⟨fun n => match (Encodable.decode n : Option Text) with | some t => !(means t n) | none => true, fun text h => ?_⟩
  have := congrFun h (Encodable.encode text)
  simp at this
end Say

/-! ## A reader that doesn't know every word -/

section Read
variable {Action : Type*}

inductive Decision | allow | ask | deny
deriving DecidableEq

/-- How strict a decision is. -/
def Decision.level : Decision → ℕ | allow => 0 | ask => 1 | deny => 2

/-- A rule as somebody reads it. Where a word is unknown, the reader has `none`. -/
structure Rule (Action : Type*) where
  names : Action → Option Bool
  decides : Option Decision

/-- The rule may name the action. -/
def Rule.may (r : Rule Action) (a : Action) : Prop := r.names a ≠ some false

open Classical in
/-- The choice, from three facts: something refuses, the first layer names the action, something asks. -/
noncomputable def choose (refuses named asks : Prop) : Decision := if refuses then .deny else if ¬ named then .deny else if asks then .ask else .allow

/-- What the harness decides. `mine` is the first layer and `theirs` all the others. -/
noncomputable def decision (mine theirs : List (Rule Action)) (a : Action) : Decision :=
  choose (∃ r ∈ mine ++ theirs, r.may a ∧ (r.decides = none ∨ r.decides = some .deny)) (∃ r ∈ mine, r.names a = some true) (∃ r ∈ mine ++ theirs, r.may a ∧ r.decides = some .ask)

/-- One reader knows less than another: where it knows something, both know the same. -/
def Rule.less (old new : Rule Action) : Prop := (∀ a, old.names a = none ∨ old.names a = new.names a) ∧ (old.decides = none ∨ old.decides = new.decides)

theorem less_mem {old new : List (Rule Action)} (h : List.Forall₂ Rule.less old new) : (∀ n ∈ new, ∃ o ∈ old, o.less n) ∧ ∀ o ∈ old, ∃ n ∈ new, o.less n := by
  induction h with
  | nil => simp
  | cons h _ ih =>
    refine ⟨fun n hn => ?_, fun o ho => ?_⟩
    · rcases List.mem_cons.1 hn with rfl | hn
      · exact ⟨_, List.mem_cons_self, h⟩
      · obtain ⟨o, ho, l⟩ := ih.1 n hn; exact ⟨o, List.mem_cons_of_mem _ ho, l⟩
    · rcases List.mem_cons.1 ho with rfl | ho
      · exact ⟨_, List.mem_cons_self, h⟩
      · obtain ⟨n, hn, l⟩ := ih.2 o ho; exact ⟨n, List.mem_cons_of_mem _ hn, l⟩

theorem may_of_less {o n : Rule Action} (l : o.less n) {a : Action} (h : n.may a) : o.may a := by
  rcases l.1 a with e | e <;> simp_all [Rule.may]

/-- An agent of today that reads a configuration of tomorrow is never looser than the agent of tomorrow. New words can be added for ever, and no old agent becomes dangerous by it. -/
theorem an_old_reader_is_never_looser {mine mine' theirs theirs' : List (Rule Action)} (h : List.Forall₂ Rule.less mine mine') (h' : List.Forall₂ Rule.less theirs theirs') (a : Action) :
    (decision mine' theirs' a).level ≤ (decision mine theirs a).level := by
  have all := less_mem (List.rel_append h h')
  unfold decision choose
  by_cases d : ∃ r ∈ mine ++ theirs, r.may a ∧ (r.decides = none ∨ r.decides = some .deny)
  · rw [ite_eq_left d]; split_ifs <;> simp [Decision.level]
  have d' : ¬ ∃ r ∈ mine' ++ theirs', r.may a ∧ (r.decides = none ∨ r.decides = some .deny) := by
    rintro ⟨n, hn, m, s⟩
    obtain ⟨o, ho, l⟩ := all.1 n hn
    refine d ⟨o, ho, may_of_less l m, ?_⟩
    rcases l.2 with e | e
    · exact Or.inl e
    · rw [e]; exact s
  by_cases p : ∃ r ∈ mine, r.names a = some true
  · have p' : ∃ r ∈ mine', r.names a = some true := by
      obtain ⟨o, ho, t⟩ := p
      obtain ⟨n, hn, l⟩ := (less_mem h).2 o ho
      refine ⟨n, hn, ?_⟩
      rcases l.1 a with e | e
      · simp [e] at t
      · rw [← e]; exact t
    rw [ite_eq_right d, ite_eq_right d', ite_eq_right (not_not.2 p), ite_eq_right (not_not.2 p')]
    by_cases q : ∃ r ∈ mine' ++ theirs', r.may a ∧ r.decides = some .ask
    · have q' : ∃ r ∈ mine ++ theirs, r.may a ∧ r.decides = some .ask := by
        obtain ⟨n, hn, m, s⟩ := q
        obtain ⟨o, ho, l⟩ := all.1 n hn
        rcases l.2 with e | e
        · exact absurd ⟨o, ho, may_of_less l m, Or.inl e⟩ d
        · exact ⟨o, ho, may_of_less l m, by rw [e]; exact s⟩
      rw [ite_eq_left q, ite_eq_left q']
    · rw [ite_eq_right q]; simp [Decision.level]
  · rw [ite_eq_right d, ite_eq_left p]; split_ifs <;> simp [Decision.level]

/-- Whatever a lower layer adds, nothing becomes looser. So a project, a plugin or a stranger can restrict an agent and can't free it. -/
theorem a_lower_layer_never_loosens (mine theirs more : List (Rule Action)) (a : Action) : (decision mine theirs a).level ≤ (decision mine (theirs ++ more) a).level := by
  have grow : ∀ {P : Rule Action → Prop}, (∃ r ∈ mine ++ theirs, P r) → ∃ r ∈ mine ++ (theirs ++ more), P r := fun ⟨r, h, p⟩ => ⟨r, by simp only [List.mem_append] at h ⊢; tauto, p⟩
  unfold decision choose
  by_cases d : ∃ r ∈ mine ++ theirs, r.may a ∧ (r.decides = none ∨ r.decides = some .deny)
  · rw [ite_eq_left d, ite_eq_left (grow d)]
  · by_cases p : ∃ r ∈ mine, r.names a = some true
    · by_cases q : ∃ r ∈ mine ++ theirs, r.may a ∧ r.decides = some .ask
      · rw [ite_eq_right d, ite_eq_right (not_not.2 p), ite_eq_left q, ite_eq_left (grow q)]; split_ifs <;> simp [Decision.level]
      · rw [ite_eq_right d, ite_eq_right (not_not.2 p), ite_eq_right q]; simp [Decision.level]
    · rw [ite_eq_right d, ite_eq_left p]; split_ifs <;> simp [Decision.level]

/-- An action that nobody has thought of is refused until the first layer names it. -/
theorem the_new_is_refused (mine theirs : List (Rule Action)) (a : Action) (h : ∀ r ∈ mine, r.names a ≠ some true) : decision mine theirs a = .deny := by
  have p : ¬ ∃ r ∈ mine, r.names a = some true := fun ⟨r, m, t⟩ => h r m t
  unfold decision choose
  rw [ite_eq_left p, ite_self]

/-- The order in which people wrote their items doesn't matter for what is allowed. -/
theorem order_is_no_matter {mine mine' theirs theirs' : List (Rule Action)} (h : mine.Perm mine') (h' : theirs.Perm theirs') (a : Action) : decision mine theirs a = decision mine' theirs' a := by
  have all : ∀ P : Rule Action → Prop, (∃ r ∈ mine ++ theirs, P r) ↔ ∃ r ∈ mine' ++ theirs', P r := fun P => exists_congr fun r => and_congr_left fun _ => (h.append h').mem_iff
  have first : ∀ P : Rule Action → Prop, (∃ r ∈ mine, P r) ↔ ∃ r ∈ mine', P r := fun P => exists_congr fun r => and_congr_left fun _ => h.mem_iff
  simp only [decision, all, first]

end Read

#print axioms guidance_can_be_written
#print axioms controls_can_be_written
#print axioms when_is_needed
#print axioms on_is_needed
#print axioms no_format_says_everything
#print axioms an_old_reader_is_never_looser
#print axioms a_lower_layer_never_loosens
#print axioms the_new_is_refused
#print axioms order_is_no_matter
