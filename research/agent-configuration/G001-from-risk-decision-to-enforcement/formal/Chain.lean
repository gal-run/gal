/- G001. From a recorded risk decision to an enforced verdict and back to the register.
   Plain Lean 4 core. No Mathlib, no axioms declared, no placeholders.

   Verdicts are ordered by permissiveness: refuse < hold < admit.
   A decision covers a scope of actions. An action no decision covers is unknown and is held. -/
namespace Chain

inductive Verdict where
  | refuse | hold | admit
  deriving DecidableEq, Repr

open Verdict

def rank : Verdict → Nat
  | refuse => 0
  | hold => 1
  | admit => 2

def meet (u v : Verdict) : Verdict := if rank u ≤ rank v then u else v

/-- `le u v`: `u` is at most as permissive as `v`. -/
abbrev le (u v : Verdict) : Prop := rank u ≤ rank v

theorem le_refl (v : Verdict) : le v v := Nat.le_refl _

theorem le_trans {x y z : Verdict} (h1 : le x y) (h2 : le y z) : le x z := Nat.le_trans h1 h2

theorem meet_le_left (u v : Verdict) : le (meet u v) u := by
  cases u <;> cases v <;> decide

theorem meet_le_right (u v : Verdict) : le (meet u v) v := by
  cases u <;> cases v <;> decide

theorem meet_mono {u u' v v' : Verdict} (hu : le u' u) (hv : le v' v) : le (meet u' v') (meet u v) := by
  cases u <;> cases v <;> cases u' <;> cases v' <;> simp_all [rank, meet]

theorem admit_le {v : Verdict} : le admit v → v = admit := by
  cases v <;> decide

theorem le_hold_of_ne {v : Verdict} : v ≠ admit → le v hold := by
  cases v <;> decide

/-! ## Decisions and their compilation -/

/-- A recorded decision as the register holds it. `none` stands for a field the record leaves empty.
    `verdict = none` is the register's "unknown". `review` is the time until which the decision stands. -/
structure Decision (A : Type) where
  scope   : A → Bool
  verdict : Option Verdict
  owner   : Option Nat
  review  : Option Nat

/-- Compile one decision at time `t` into a verdict for the actions it covers.
    Any empty field, an unknown verdict or a lapsed review gives `hold`. -/
def Decision.rule {A : Type} (d : Decision A) (t : Nat) : Verdict :=
  match d.verdict, d.owner, d.review with
  | some v, some _, some r => if t < r then v else hold
  | _, _, _ => hold

theorem rule_admit {A : Type} (d : Decision A) (t : Nat) (h : d.rule t = admit) :
    d.verdict = some admit ∧ d.owner.isSome ∧ ∃ r, d.review = some r ∧ t < r := by
  unfold Decision.rule at h
  split at h
  · rename_i v o r hv ho hr
    by_cases ht : t < r
    · rw [ite_eq_left ht] at h
      exact ⟨by rw [hv, h], by rw [ho]; rfl, r, hr, ht⟩
    · rw [ite_eq_right ht] at h; cases h
  · cases h

/-- Fold one decision's verdict into the verdict of the decisions after it. -/
def fold (r : Verdict) : Option Verdict → Verdict
  | none => r
  | some w => meet r w

/-- Combine every decision that covers the action. No covering decision gives `none`. -/
def combine {A : Type} (t : Nat) (a : A) : List (Decision A) → Option Verdict
  | [] => none
  | d :: ds => if d.scope a then some (fold (d.rule t) (combine t a ds)) else combine t a ds

/-- The register's verdict. An action no decision covers is unknown and is held. -/
def register_verdict {A : Type} (ds : List (Decision A)) (t : Nat) (a : A) : Verdict :=
  (combine t a ds).getD hold

theorem combine_none {A : Type} (t : Nat) (a : A) :
    ∀ l : List (Decision A), combine t a l = none → ∀ x, x ∈ l → x.scope a = false := by
  intro l
  induction l with
  | nil => intro _ x hx; cases hx
  | cons y ys ih =>
    intro hn x hx
    simp only [combine] at hn
    by_cases hy : y.scope a = true
    · rw [ite_eq_left hy] at hn; cases hn
    · rw [ite_eq_right hy] at hn
      cases List.mem_cons.mp hx with
      | inl hxy => subst hxy; simpa using hy
      | inr hxs => exact ih hn x hxs

/-- The combined verdict is at most as permissive as every covering decision. -/
theorem combine_le_each {A : Type} (t : Nat) (a : A) :
    ∀ (l : List (Decision A)) (v : Verdict), combine t a l = some v →
      ∀ x, x ∈ l → x.scope a = true → le v (x.rule t) := by
  intro l
  induction l with
  | nil => intro v h; cases h
  | cons d ds ih =>
    intro v h x hx hxs
    simp only [combine] at h
    by_cases hs : d.scope a = true
    · rw [ite_eq_left hs] at h
      injection h with h
      cases hc : combine t a ds with
      | none =>
        rw [hc] at h; simp only [fold] at h; subst h
        cases List.mem_cons.mp hx with
        | inl hxd => subst hxd; exact le_refl _
        | inr hin => rw [combine_none t a ds hc x hin] at hxs; cases hxs
      | some w =>
        rw [hc] at h; simp only [fold] at h; subst h
        cases List.mem_cons.mp hx with
        | inl hxd => subst hxd; exact meet_le_left _ _
        | inr hin => exact le_trans (meet_le_right _ _) (ih w hc x hin hxs)
    · rw [ite_eq_right hs] at h
      cases List.mem_cons.mp hx with
      | inl hxd => subst hxd; rw [hxs] at hs; exact absurd rfl hs
      | inr hin => exact ih v h x hin hxs

theorem combine_some_cover {A : Type} (t : Nat) (a : A) :
    ∀ (l : List (Decision A)) (v : Verdict), combine t a l = some v → ∃ x, x ∈ l ∧ x.scope a = true := by
  intro l
  induction l with
  | nil => intro v h; cases h
  | cons d ds ih =>
    intro v h
    simp only [combine] at h
    by_cases hs : d.scope a = true
    · exact ⟨d, List.mem_cons_self .., hs⟩
    · rw [ite_eq_right hs] at h
      obtain ⟨x, hx, hxs⟩ := ih v h
      exact ⟨x, List.mem_cons_of_mem _ hx, hxs⟩

/-! ## P2a. Fail-closed derivation -/

/-- An admitted action has a covering decision, and every covering decision is complete, current and `admit`. -/
theorem admit_needs_complete {A : Type} (ds : List (Decision A)) (t : Nat) (a : A) :
    register_verdict ds t a = admit →
    (∃ d, d ∈ ds ∧ d.scope a = true) ∧
    ∀ d, d ∈ ds → d.scope a = true →
      d.verdict = some admit ∧ d.owner.isSome ∧ ∃ r, d.review = some r ∧ t < r := by
  intro h
  unfold register_verdict at h
  cases hc : combine t a ds with
  | none => rw [hc] at h; cases h
  | some v =>
    rw [hc] at h
    simp only [Option.getD] at h
    subst h
    refine ⟨combine_some_cover t a ds admit hc, ?_⟩
    intro d hd hds
    exact rule_admit d t (admit_le (combine_le_each t a ds admit hc d hd hds))

/-! ## P3. Monotone tightening -/

/-- `tightens ds ds'`: `ds'` keeps the decisions of `ds` in order, with the same scope and at most the same
    verdict at every time, followed by extra decisions that never admit. -/
def tightens {A : Type} : List (Decision A) → List (Decision A) → Prop
  | [], extra => ∀ e, e ∈ extra → ∀ t, e.rule t ≠ admit
  | d :: ds, d' :: ds' => d'.scope = d.scope ∧ (∀ t, le (d'.rule t) (d.rule t)) ∧ tightens ds ds'
  | _ :: _, [] => False

theorem combine_extra {A : Type} (t : Nat) (a : A) :
    ∀ (extra : List (Decision A)), (∀ e, e ∈ extra → ∀ t, e.rule t ≠ admit) →
      ∀ v, combine t a extra = some v → v ≠ admit := by
  intro extra
  induction extra with
  | nil => intro _ v h; cases h
  | cons e es ih =>
    intro hx v h
    have hes : ∀ x, x ∈ es → ∀ t, x.rule t ≠ admit := fun x hx' => hx x (List.mem_cons_of_mem _ hx')
    simp only [combine] at h
    by_cases hs : e.scope a = true
    · rw [ite_eq_left hs] at h
      injection h with h
      subst h
      intro hm
      cases hc : combine t a es with
      | none => rw [hc] at hm; exact hx e (List.mem_cons_self ..) t hm
      | some w =>
        rw [hc] at hm
        exact hx e (List.mem_cons_self ..) t (admit_le (hm ▸ meet_le_left (e.rule t) w))
    · rw [ite_eq_right hs] at h
      exact ih hes v h

/-- Order on optional verdicts, read through "no covering decision means hold". -/
def optLe : Option Verdict → Option Verdict → Prop
  | none, none => True
  | some v', none => le v' hold
  | none, some _ => False
  | some v', some w => le v' w

theorem combine_tightens {A : Type} (t : Nat) (a : A) :
    ∀ (ds ds' : List (Decision A)), tightens ds ds' → optLe (combine t a ds') (combine t a ds) := by
  intro ds
  induction ds with
  | nil =>
    intro ds' h
    simp only [combine]
    cases hc : combine t a ds' with
    | none => trivial
    | some v => exact le_hold_of_ne (combine_extra t a ds' h v hc)
  | cons d ds ih =>
    intro ds' h
    cases ds' with
    | nil => exact h.elim
    | cons d' ds' =>
      obtain ⟨hsc, hle, hrest⟩ := h
      have ihr := ih ds' hrest
      simp only [combine, hsc]
      by_cases hs : d.scope a = true
      · rw [ite_eq_left hs, ite_eq_left hs]
        show le (fold (d'.rule t) (combine t a ds')) (fold (d.rule t) (combine t a ds))
        cases hc : combine t a ds <;> cases hc' : combine t a ds' <;> rw [hc, hc'] at ihr <;> simp only [fold]
        · exact hle t
        · exact le_trans (meet_le_left _ _) (hle t)
        · exact ihr.elim
        · exact meet_mono (hle t) ihr
      · rw [ite_eq_right hs, ite_eq_right hs]
        exact ihr

theorem monotone_tightening {A : Type} (ds ds' : List (Decision A)) (h : tightens ds ds') (t : Nat) (a : A) :
    register_verdict ds' t a = admit → register_verdict ds t a = admit := by
  intro h'
  unfold register_verdict at h' ⊢
  have ho := combine_tightens t a ds ds' h
  cases hc : combine t a ds <;> cases hc' : combine t a ds' <;> rw [hc, hc'] at ho <;>
    rw [hc'] at h' <;> simp only [Option.getD] at h' ⊢
  · cases h'
  · subst h'; exact absurd (show le admit hold from ho) (by decide)
  · cases h'
  · subst h'; exact admit_le ho

/-! ## Releases and enforcement points -/

structure Release (A : Type) where
  version : Nat
  signed  : Bool
  expires : Nat
  rule    : Nat → A → Verdict

/-- The verdict a running gate computes. A missing, unsigned, expired or superseded release holds. -/
def gate {A : Type} (current : Nat) : Option (Release A) → Nat → A → Verdict
  | none, _, _ => hold
  | some l, t, a =>
    if l.signed = true ∧ t < l.expires ∧ l.version = current then l.rule t a else hold

/-- P1. Soundness of the gate with respect to the release it holds. -/
theorem gate_sound {A : Type} (current : Nat) (l : Release A) (t : Nat) (a : A) :
    gate current (some l) t a = admit →
    l.signed = true ∧ t < l.expires ∧ l.version = current ∧ l.rule t a = admit := by
  intro h
  dsimp only [gate] at h
  by_cases hc : l.signed = true ∧ t < l.expires ∧ l.version = current
  · rw [ite_eq_left hc] at h; exact ⟨hc.1, hc.2.1, hc.2.2, h⟩
  · rw [ite_eq_right hc] at h; cases h

/-- P2b. Fail-closed delivery: no release, or a release that fails any check, never admits. -/
theorem gate_fail_closed {A : Type} (current : Nat) (ol : Option (Release A)) (t : Nat) (a : A)
    (bad : ∀ l, ol = some l → ¬(l.signed = true ∧ t < l.expires ∧ l.version = current)) :
    gate current ol t a ≠ admit := by
  intro h
  cases ol with
  | none => cases h
  | some l =>
    have hs := gate_sound current l t a h
    exact bad l rfl ⟨hs.1, hs.2.1, hs.2.2.1⟩

/-! ## The host around the gate

   A hook runs inside a host. The host decides what happens when the hook is not eligible to run
   (disabled, untrusted, removed) or when it errors, times out or answers malformed. -/

inductive Outcome where
  | answered (v : Verdict)
  | failed
  | notRun

def effect (failDefault skipDefault : Verdict) : Outcome → Verdict
  | .answered v => v
  | .failed => failDefault
  | .notRun => skipDefault

/-- The effect admits only what the gate admitted exactly when neither host default is `admit`. -/
theorem host_fail_closed_iff (f s : Verdict) :
    (∀ o, effect f s o = admit → o = .answered admit) ↔ (f ≠ admit ∧ s ≠ admit) := by
  constructor
  · intro h
    refine ⟨fun hf => ?_, fun hs => ?_⟩
    · have := h .failed (by simp [effect, hf]); cases this
    · have := h .notRun (by simp [effect, hs]); cases this
  · rintro ⟨hf, hs⟩ o ho
    cases o with
    | answered v => simp [effect] at ho; rw [ho]
    | failed => exact absurd ho hf
    | notRun => exact absurd ho hs

/-! ## Attestation and the register's view of each point -/

/-- What an independent reader of the host's effective hook inventory reports. `eligible` is the host's
    own decision that the hook will run; `present` is only that its files and entries exist. -/
structure Attestation where
  point    : Nat
  time     : Nat
  version  : Nat
  eligible : Bool
  present  : Bool

inductive Status where
  | active | drift
  deriving DecidableEq, Repr

/-- The register calls a point active at `t` when some attestation within the last `T` reports it
    eligible on the current version. Anything else, including silence, is drift. -/
def status (log : List Attestation) (current T p t : Nat) : Status :=
  if log.any (fun x => x.point == p && t ≤ x.time + T && x.time ≤ t && x.eligible && x.version == current)
  then .active else .drift

/-- The world: whether point `p` was eligible at time `s`, and which version it ran. -/
structure World where
  eligible : Nat → Nat → Bool
  version  : Nat → Nat → Nat

def truthful (w : World) (log : List Attestation) : Prop :=
  ∀ x, x ∈ log → x.eligible = w.eligible x.point x.time ∧ x.version = w.version x.point x.time

/-- P4. An `active` status is sound: the point was eligible on the current release at some time within `T`. -/
theorem active_sound (w : World) (log : List Attestation) (current T p t : Nat) (ht : truthful w log) :
    status log current T p t = .active →
    ∃ s, t ≤ s + T ∧ s ≤ t ∧ w.eligible p s = true ∧ w.version p s = current := by
  intro h
  unfold status at h
  by_cases hc : log.any (fun x => x.point == p && t ≤ x.time + T && x.time ≤ t && x.eligible && x.version == current) = true
  · obtain ⟨x, hx, hp⟩ := List.any_eq_true.mp hc
    simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at hp
    obtain ⟨⟨⟨⟨hpt, hlo⟩, hhi⟩, hel⟩, hver⟩ := hp
    obtain ⟨he, hv⟩ := ht x hx
    refine ⟨x.time, hlo, hhi, ?_, ?_⟩
    · rw [← hpt, ← he]; exact hel
    · rw [← hpt, ← hv]; exact hver
  · simp only [hc] at h; cases h

/-- P5. No silent disablement: a point that was not eligible on the current release at any time in the
    last `T` is reported as drift. -/
theorem no_silent_disablement (w : World) (log : List Attestation) (current T p t : Nat) (ht : truthful w log)
    (off : ∀ s, t ≤ s + T → s ≤ t → ¬(w.eligible p s = true ∧ w.version p s = current)) :
    status log current T p t = .drift := by
  cases h : status log current T p t with
  | drift => rfl
  | active =>
    obtain ⟨s, h1, h2, h3, h4⟩ := active_sound w log current T p t ht h
    exact absurd ⟨h3, h4⟩ (off s h1 h2)

/-- H3 as a theorem. A point disabled from time `d` onward is drift at every `t ≥ d + T`. -/
theorem disablement_visible_within_T (w : World) (log : List Attestation) (current T p d : Nat)
    (ht : truthful w log) (offAfter : ∀ s, d ≤ s → w.eligible p s = false) :
    ∀ t, d + T ≤ t → status log current T p t = .drift := by
  intro t hdt
  apply no_silent_disablement w log current T p t ht
  intro s h1 _ ⟨he, _⟩
  have : d ≤ s := by omega
  rw [offAfter s this] at he
  cases he

/-- Presence is not activation. A register that reads `present` in place of `eligible` reports active for a
    point that never ran. This is the motivating case: a trusted, present, disabled hook. -/
def status_by_presence (log : List Attestation) (current T p t : Nat) : Status :=
  if log.any (fun x => x.point == p && t ≤ x.time + T && x.time ≤ t && x.present && x.version == current)
  then .active else .drift

theorem presence_unsound :
    ∃ (w : World) (log : List Attestation), truthful w log ∧
      status_by_presence log 7 10 1 5 = .active ∧ ∀ s, w.eligible 1 s = false := by
  refine ⟨⟨fun _ _ => false, fun _ _ => 7⟩, [⟨1, 5, 7, false, true⟩], ?_, ?_, ?_⟩
  · intro x hx
    simp only [List.mem_singleton] at hx
    subst hx
    exact ⟨rfl, rfl⟩
  · decide
  · intro s; rfl

/-! ## The whole chain: enforced or reported -/

/-- Main theorem. Assume truthful attestation and a host with no `admit` default. For any point and time,
    either the register reports drift, or within the last `T` the point was eligible on the current release.
    When it was eligible and answered, an admitted effect is one the current release's rule admits. -/
theorem enforced_or_reported (w : World) (log : List Attestation) (current T p t : Nat)
    (ht : truthful w log) :
    status log current T p t = .drift ∨
    ∃ s, t ≤ s + T ∧ s ≤ t ∧ w.eligible p s = true ∧ w.version p s = current := by
  cases h : status log current T p t with
  | drift => exact .inl rfl
  | active => exact .inr (active_sound w log current T p t ht h)

theorem effect_sound {A : Type} (f s : Verdict) (hf : f ≠ admit) (hs : s ≠ admit)
    (current : Nat) (l : Release A) (t : Nat) (a : A) (o : Outcome)
    (ho : ∀ v, o = .answered v → v = gate current (some l) t a) :
    effect f s o = admit → l.version = current ∧ l.rule t a = admit := by
  intro he
  have := (host_fail_closed_iff f s).mpr ⟨hf, hs⟩ o he
  have hg := ho admit this
  have := gate_sound current l t a hg.symm
  exact ⟨this.2.2.1, this.2.2.2⟩

end Chain

#print axioms Chain.admit_needs_complete
#print axioms Chain.monotone_tightening
#print axioms Chain.gate_sound
#print axioms Chain.gate_fail_closed
#print axioms Chain.host_fail_closed_iff
#print axioms Chain.active_sound
#print axioms Chain.no_silent_disablement
#print axioms Chain.disablement_visible_within_T
#print axioms Chain.presence_unsound
#print axioms Chain.enforced_or_reported
#print axioms Chain.effect_sound
