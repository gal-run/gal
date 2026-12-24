/-
Each team sees only its own: what accounts-api must do, written without looking at how it does it.

A request says something about itself (`claims`), and that must never matter. What counts is what the
service wrote down before: which sign-ins live and for which teams, and which keys there are.
Check it with: lean Teams.lean
-/

abbrev Team := Nat
abbrev Word := Nat

/-- What the service wrote down. -/
structure Kept where
  /-- The sign-in with this word: when it ends, the teams GitHub named, and the one it looks at. -/
  signIn : Word → Option (Nat × List Team × Team)
  /-- The team that a key belongs to. -/
  key : Word → Option Team
  /-- Which teams may use this now: the list of guests, or the file that another program keeps. Both can change while a sign-in lives. -/
  invited : Team → Bool

inductive Does | read | send
deriving DecidableEq

structure Request where
  does : Does
  cookie : Option Word
  bearer : Option Word
  /-- The team that the request itself names, in a header for example. -/
  claims : Option Team

/-- The team whose folder the request gets, or none. -/
def reaches (k : Kept) (now : Nat) (r : Request) : Option Team :=
  match r.does with
  | .read => do
    let (ends, teams, at_) ← k.signIn (← r.cookie)
    if now < ends && teams.contains at_ && k.invited at_ then some at_ else none
  | .send => do
    let team ← k.key (← r.bearer)
    if k.invited team then some team else none

/-- Who reads a team is signed in now, GitHub named that team, and it is still invited. -/
theorem read_only_own (k : Kept) (now : Nat) (r : Request) (t : Team) (h : r.does = .read) (g : reaches k now r = some t) :
    ∃ w ends teams, r.cookie = some w ∧ k.signIn w = some (ends, teams, t) ∧ now < ends ∧ t ∈ teams ∧ k.invited t = true := by
  cases hc : r.cookie with
  | none => simp [reaches, h, hc] at g
  | some w =>
    cases hs : k.signIn w with
    | none => simp [reaches, h, hc, hs] at g
    | some s =>
      obtain ⟨ends, teams, at_⟩ := s
      simp [reaches, h, hc, hs] at g
      obtain ⟨⟨⟨live, named⟩, may⟩, rfl⟩ := g
      exact ⟨w, ends, teams, rfl, hs, live, named, may⟩

/-- Who sends for a team has a key of that team. -/
theorem send_only_with_its_key (k : Kept) (now : Nat) (r : Request) (t : Team) (h : r.does = .send) (g : reaches k now r = some t) :
    ∃ w, r.bearer = some w ∧ k.key w = some t ∧ k.invited t = true := by
  cases hb : r.bearer with
  | none => simp [reaches, h, hb] at g
  | some w =>
    cases hk : k.key w with
    | none => simp [reaches, h, hb, hk] at g
    | some team =>
      simp [reaches, h, hb, hk] at g
      obtain ⟨may, rfl⟩ := g
      exact ⟨w, rfl, hk, may⟩

/-- What a request says about its team changes nothing. -/
theorem claims_never_matter (k : Kept) (now : Nat) (r : Request) (c : Option Team) :
    reaches k now { r with claims := c } = reaches k now r := rfl

/-- A key can't read, however good it is. -/
theorem a_key_never_reads (k : Kept) (now : Nat) (r : Request) (h : r.does = .read) (none_ : r.cookie = none) :
    reaches k now r = none := by
  simp [reaches, h, none_]

/-- A sign-in can't send: a page that somebody opens can't write for them. -/
theorem a_sign_in_never_sends (k : Kept) (now : Nat) (r : Request) (h : r.does = .send) (none_ : r.bearer = none) :
    reaches k now r = none := by
  simp [reaches, h, none_]

/-- When nobody is invited, nobody gets anything. -/
theorem closed_is_closed (k : Kept) (now : Nat) (r : Request) (h : ∀ t, k.invited t = false) : reaches k now r = none := by
  cases g : reaches k now r with
  | none => rfl
  | some t =>
    cases d : r.does with
    | read =>
      obtain ⟨_, _, _, _, _, _, _, may⟩ := read_only_own k now r t d g
      simp [h t] at may
    | send =>
      obtain ⟨_, _, _, may⟩ := send_only_with_its_key k now r t d g
      simp [h t] at may

/-- At the end of its hours a sign-in is over. -/
theorem over_is_over (k : Kept) (now ends : Nat) (teams : List Team) (at_ : Team) (w : Word) (r : Request)
    (h : r.does = .read) (hc : r.cookie = some w) (hs : k.signIn w = some (ends, teams, at_)) (late : ends ≤ now) :
    reaches k now r = none := by
  simp [reaches, h, hc, hs, Nat.not_lt.mpr late]

/-- And it isn't empty: a person whom all this holds for does see the team. -/
theorem who_may_gets_it (k : Kept) (now ends : Nat) (teams : List Team) (t : Team) (w : Word) (r : Request)
    (h : r.does = .read) (hc : r.cookie = some w) (hs : k.signIn w = some (ends, teams, t)) (live : now < ends)
    (named : t ∈ teams) (may : k.invited t = true) : reaches k now r = some t := by
  simp [reaches, h, hc, hs, live, named, may]

#print axioms read_only_own
#print axioms send_only_with_its_key
#print axioms claims_never_matter
#print axioms closed_is_closed
#print axioms over_is_over
#print axioms who_may_gets_it
