/-
Question 004, formal model: when an item of configuration moved unchanged from one agent to another keeps what it
guaranteed.

Stated with Mathlib's finite sets and checked by Lean 4. Lean checks the deductions. The premises are the definitions
below; which agent reads which other agent's items (M8) and which law each agent applies (M7, question 003) are
measurements, not theorems.

An agent's law of composition, for one action, maps the set of items that apply to one decision. An item guarantees a
decision in a configuration when that decision, or a stricter one, comes out of every larger configuration: whatever
else the user, the project, a plugin or an administrator adds. Porting an item copies its text; whether its guarantee
comes with it depends only on the target's law.
-/
module

public import Mathlib.Data.Finset.Lattice.Fold
public import Mathlib.Order.Fin.Basic
public import Mathlib.Order.Monotone.Basic

@[expose] public section

namespace Portability

/-- How strict a decision on an action is: allow < ask < deny (question 003, after Claude Code's three rule lists). -/
abbrev Decision := Fin 3

def allow : Decision := 0
def ask : Decision := 1
def deny : Decision := 2

variable {ι : Type*}

/-- A law of composition guarantees decision d for configuration R when every configuration containing R decides d or
stricter. -/
def guarantees (law : Finset ι → Decision) (R : Finset ι) (d : Decision) : Prop :=
  ∀ R', R ⊆ R' → d ≤ law R'

/-! ## 1. A guarantee survives every addition exactly when the law is monotone -/

/-- Every outcome of a law is a guarantee if and only if the law is monotone: adding items never loosens the decision. -/
theorem outcomes_guaranteed_iff_monotone (law : Finset ι → Decision) :
    (∀ R, guarantees law R (law R)) ↔ Monotone law :=
  ⟨fun h _ _ hRR' => h _ _ hRR', fun h _ _ hRR' => h hRR'⟩

/-- Ported into an agent whose law is monotone, an item that decides d keeps deciding d or stricter whatever is added. -/
theorem port_keeps {law : Finset ι → Decision} (hlaw : Monotone law) {R : Finset ι} {d : Decision}
    (h : d ≤ law R) : guarantees law R d :=
  fun _ hRR' => h.trans (hlaw hRR')

/-! ## 2. The strictest-wins law is monotone; a law of rank is not -/

/-- Deny-wins over the items that apply (question 003, section 1): the strictest decision among them, or the default. -/
def denyWins (decision : ι → Decision) (dflt : Decision) (R : Finset ι) : Decision :=
  dflt ⊔ R.sup decision

theorem denyWins_monotone (decision : ι → Decision) (dflt : Decision) : Monotone (denyWins decision dflt) :=
  fun _ _ h => sup_le_sup_left (Finset.sup_mono h) dflt

/-- A law of rank on two items: `true` stands at the higher scope and allows, `false` at the lower and denies. The
item at the highest scope present decides, as where a higher scope's value or list replaces a lower one's. -/
def byRank (R : Finset Bool) : Decision :=
  if true ∈ R then allow else if false ∈ R then deny else ask

/-- The same deny item, ported unchanged: guaranteed under deny-wins, lost under a law of rank once a higher scope adds
an allow. The text is portable; the guarantee is not. -/
theorem port_can_lose :
    guarantees (denyWins (fun b => if b then allow else deny) ask) {false} deny ∧
      byRank {false} = deny ∧ ¬ guarantees byRank {false} deny := by
  refine ⟨port_keeps (denyWins_monotone _ _) (by decide), by decide, fun h => ?_⟩
  have := h {false, true} (by decide)
  revert this
  decide

end Portability
