/-
Question 003, formal model: how the parts of an agent's configuration compose, and which ways of composing let a
control hold whatever else is added.

Stated with Mathlib's finite sets and lists and checked by Lean 4. Lean checks the deductions. The premises are the
definitions below, each a composition rule that agents document (../README.md, section 2); which agent documents which
rule is a measurement (M7), not a theorem.

A configuration's items that apply to one action form a finite set. A rule of composition turns them into one outcome.
Two kinds of rule appear in the documentation:
- a join over the set (a deny rule beats allow and ask; any blocking hook blocks; hidden paths and lists add up;
  confinements intersect): the outcome depends only on which items apply, and adding items moves it one way only;
- a rule that depends on order or rank (the first matching rule decides; the list at the highest scope replaces the
  others): adding an item can move the outcome either way.
-/
module

public import Mathlib.Data.Finset.Lattice.Fold
public import Mathlib.Data.Set.Lattice.Indexed
public import Mathlib.Order.Fin.Basic

@[expose] public section

namespace Composition

/-- How strict a decision on an action is: allow < ask < deny, Claude Code's three rule lists (V1). -/
abbrev Decision := Fin 3

def allow : Decision := 0
def ask : Decision := 1
def deny : Decision := 2

variable {ι Action : Type*}

/-! ## 1. A deny rule beats allow and ask (deny-wins) -/


/-- Deny-wins: the strictest decision among the rules in R that match action a, or the default d if stricter. -/
def denyWins (applies : ι → Action → Bool) (decision : ι → Decision) (d : Decision) (R : Finset ι) (a : Action) :
    Decision :=
  d ⊔ (R.filter fun i => applies i a).sup decision

/-- Adding rules, at any scope and in any position, never makes a deny-wins decision less strict. -/
theorem denyWins_monotone (applies : ι → Action → Bool) (decision : ι → Decision) (d : Decision) {R R' : Finset ι}
    (h : R ⊆ R') (a : Action) : denyWins applies decision d R a ≤ denyWins applies decision d R' a :=
  sup_le_sup_left (Finset.sup_mono (Finset.filter_subset_filter _ h)) d

/-- A matching deny rule holds whatever is added: the decision stays deny. -/
theorem deny_holds (applies : ι → Action → Bool) (decision : ι → Decision) (d : Decision) {R R' : Finset ι}
    {i : ι} {a : Action} (hi : i ∈ R) (ha : applies i a = true) (hd : decision i = deny) (h : R ⊆ R') :
    denyWins applies decision d R' a = deny := by
  have hle : deny ≤ denyWins applies decision d R' a := by
    have hmem : i ∈ R'.filter fun j => applies j a := Finset.mem_filter.mpr ⟨h hi, ha⟩
    exact hd ▸ le_sup_of_le_right (Finset.le_sup hmem)
  exact le_antisymm (Fin.le_last _) hle

/-- Read in any order, the same rules give the same deny-wins decision. -/
theorem denyWins_order_free [DecidableEq ι] (applies : ι → Action → Bool) (decision : ι → Decision) (d : Decision) {L L' : List ι}
    (h : L.Perm L') (a : Action) :
    denyWins applies decision d L.toFinset a = denyWins applies decision d L'.toFinset a := by
  rw [List.toFinset_eq_of_perm L L' h]

/-! ## 2. The first matching rule decides (first-match) -/

/-- First-match: the decision of the first rule in L that matches a, or the default d if none does. -/
def firstMatch (applies : ι → Action → Bool) (decision : ι → Decision) (d : Decision) (L : List ι) (a : Action) :
    Decision :=
  ((L.find? fun i => applies i a).map decision).getD d

/-- Under first-match, one rule added in front turns a deny into an allow. -/
theorem firstMatch_can_loosen :
    ∃ (applies : Bool → Unit → Bool) (decision : Bool → Decision) (L X : List Bool),
      firstMatch applies decision ask (X ++ L) () < firstMatch applies decision ask L () :=
  ⟨fun _ _ => true, fun b => if b then deny else allow, [true], [false], by decide⟩

/-- Under first-match, the same rules read in another order decide differently. -/
theorem firstMatch_order_matters :
    ∃ (applies : Bool → Unit → Bool) (decision : Bool → Decision) (L L' : List Bool),
      L.Perm L' ∧ firstMatch applies decision ask L () ≠ firstMatch applies decision ask L' () :=
  ⟨fun _ _ => true, fun b => if b then deny else allow, [true, false], [false, true], List.Perm.swap _ _ _,
    by decide⟩

/-! ## 3. Hooks: every matching hook runs, and any one that blocks blocks -/

/-- Any-block: the action is blocked if some hook in H that runs for it blocks it. -/
def anyBlocks (blocks : ι → Action → Bool) (H : Finset ι) (a : Action) : Bool :=
  H.sup fun h => blocks h a

/-- A blocking hook holds whatever hooks are added at other scopes. -/
theorem block_holds (blocks : ι → Action → Bool) {H H' : Finset ι} {h : ι} {a : Action} (hh : h ∈ H)
    (hb : blocks h a = true) (hH : H ⊆ H') : anyBlocks blocks H' a = true := by
  have : blocks h a ≤ anyBlocks blocks H' a := Finset.le_sup (f := fun h => blocks h a) (hH hh)
  rw [hb] at this
  exact top_le_iff.mp this

/-! ## 4. Confinement and hidden content -/

/-- The paths a sandbox lets the agent write: those every confinement in S allows. -/
def confined {Path : Type*} (allows : ι → Set Path) (S : Finset ι) : Set Path :=
  S.inf allows

/-- Adding confinements can only shrink what the agent may reach. -/
theorem confined_shrinks {Path : Type*} (allows : ι → Set Path) {S S' : Finset ι} (h : S ⊆ S') :
    confined allows S' ⊆ confined allows S :=
  Finset.inf_mono h

/-- The paths hidden from the agent: those any ignore file in F hides. -/
def hidden {Path : Type*} (hides : ι → Set Path) (F : Finset ι) : Set Path :=
  F.sup hides

/-- Adding ignore files can only hide more. -/
theorem hidden_grows {Path : Type*} (hides : ι → Set Path) {F F' : Finset ι} (h : F ⊆ F') :
    hidden hides F ⊆ hidden hides F' :=
  Finset.sup_mono h

/-! ## 5. A list set at several scopes: merged or replaced -/

/-- Merged: the deny patterns of every scope in S, together. -/
def merged {Pattern : Type*} (denies : ι → Set Pattern) (S : Finset ι) : Set Pattern :=
  S.sup denies

/-- Merged lists keep every deny pattern whatever another scope adds. -/
theorem merged_keeps {Pattern : Type*} (denies : ι → Set Pattern) {S S' : Finset ι} (h : S ⊆ S') :
    merged denies S ⊆ merged denies S' :=
  Finset.sup_mono h

/-- Replaced: the list of the highest-ranked scope in L (scopes listed from highest to lowest) that sets one. -/
def replaced {Pattern : Type*} (sets : ι → Option (Set Pattern)) (L : List ι) : Set Pattern :=
  (L.findSome? sets).getD ∅

/-- Under replacement, a scope ranked above drops a deny pattern that a lower scope set. -/
theorem replaced_can_drop :
    ∃ (sets : Bool → Option (Set Unit)) (L : List Bool),
      () ∈ replaced sets L ∧ () ∉ replaced sets (false :: L) :=
  ⟨fun b => if b then some {()} else some ∅, [true], by simp [replaced]⟩

end Composition
