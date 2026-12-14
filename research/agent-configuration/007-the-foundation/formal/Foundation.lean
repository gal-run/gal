/-
Question 007, formal model: the foundation's guarantee, over the two boundaries an agent has.

Builds on question 006's model (`Guarantee`), imported unchanged. There, one harness decides on actions. Here an agent
has two decision points on the way to an effect. The tool-call boundary decides on the tool calls the model makes.
The process boundary (an operating-system sandbox) decides on the system calls of the processes a tool call starts,
such as a shell command and every program it runs. An effect is reached either by a tool call itself (a file tool
reading a file) or by a system call of one of its processes (`cat`, a Python one-liner, a script). A route through a
process is stopped if either point stops it.

Section 1 proves what question 006 argued but did not prove: a guarantee holds on every route when each boundary
meets the four requirements for the effects it observes. It also proves that every route needs one. Section 2 shows
that a tool-call boundary alone, however exact on its own tools, does not carry the guarantee through a process.
Section 3 proves that the reference code's law, the stricter decision of the rules that apply, is monotone and keeps
each rule's own decision. It is therefore the law `four_suffice` asks for.
-/
module

public import Guarantee

@[expose] public section

namespace Foundation

open Guarantee

variable {Act Sys Eff Rule : Type*}

/-- An agent with two boundaries. `Act` are tool calls, `Sys` system calls; `spawns a s` says that system call `s` is
made by a process that tool call `a` starts. -/
structure Agent (Act Sys Eff Rule : Type*) where
  /-- the tool-call boundary; its `effect` is what a tool call does itself, not through a process -/
  tool : Harness Act Eff Rule
  /-- the process boundary; its `effect` is what a system call does -/
  proc : Harness Sys Eff Rule
  /-- the system calls of the processes a tool call starts -/
  spawns : Act → Sys → Prop

/-- Rules R guarantee decision d on the effects X in every configuration that contains R, on both routes. On the
direct route the tool call is decided d or stricter. On a process route the stricter of the two decisions is d or
stricter: either the tool call or the system call is stopped. -/
def Holds (A : Agent Act Sys Eff Rule) (R : Finset Rule) (X : Eff → Prop) (d : Decision) : Prop :=
  ∀ C, R ⊆ C → ∀ a,
    (Reaches A.tool X a → d ≤ outcome A.tool C a) ∧
    (∀ s, A.spawns a s → Reaches A.proc X s → d ≤ max (outcome A.tool C a) (outcome A.proc C s))

/-- The four requirements of question 006, for one boundary. -/
def MeetsFour {B : Type*} (H : Harness B Eff Rule) (R : Finset Rule) (X : Eff → Prop) (d : Decision) : Prop :=
  Mediates H X ∧ Covers H R X ∧ Carries H d ∧ Monotone H.law ∧ Decides H R d

/-! ## 1. Two boundaries, each meeting the four requirements, carry the guarantee on every route -/

/-- If the tool-call boundary meets the four requirements for the effects tool calls have themselves, and the process
boundary meets them for the effects of system calls, the guarantee holds on every route, whatever else is added. -/
theorem two_boundaries_suffice {A : Agent Act Sys Eff Rule} {R : Finset Rule} {X : Eff → Prop} {d : Decision}
    (hT : MeetsFour A.tool R X d) (hP : MeetsFour A.proc R X d) : Holds A R X d := by
  obtain ⟨hTE, hTV, hTD, hTL, hTR⟩ := hT
  obtain ⟨hPE, hPV, hPD, hPL, hPR⟩ := hP
  intro C hRC a
  refine ⟨four_suffice hTE hTV hTD hTL hTR C hRC a, fun s _ hs => ?_⟩
  exact le_max_of_le_right (four_suffice hPE hPV hPD hPL hPR C hRC s hs)

/-- Every route needs a boundary that asks: where a process route to the effect passes a tool call and a system call
that neither boundary asks about, no guarantee stricter than allow holds. -/
theorem every_route_needs_a_boundary {A : Agent Act Sys Eff Rule} {R : Finset Rule} {X : Eff → Prop} {d : Decision}
    (hd : allow < d) (h : Holds A R X d) {a : Act} {s : Sys} (has : A.spawns a s) (hs : Reaches A.proc X s) :
    A.tool.consulted a = true ∨ A.proc.consulted s = true := by
  by_contra hc
  rw [not_or, Bool.not_eq_true, Bool.not_eq_true] at hc
  have hle := (h R (Finset.Subset.refl R) a).2 s has hs
  rw [outcome, outcome, ite_eq_right (by simp [hc.1]), ite_eq_right (by simp [hc.2]), max_self] at hle
  exact absurd hle (not_le.2 hd)

/-! ## 2. The tool-call boundary alone does not carry the guarantee through a process -/

/-- One shell tool call, which has no effect of its own, starts one process whose one system call reads the file. The
tool-call boundary asks before the call and carries a deny, under a monotone law, but its rule names the file tool,
so it does not apply to the shell. No process boundary asks. This is measurement M12's `tool-rules` configuration
and its `shell-script` channel. -/
def toolRulesOnly : Agent Unit Unit Unit Unit :=
  { tool := { effect := fun _ _ => False, consulted := fun _ => true, applies := fun _ _ => false,
              enforce := id, law := oneRule },
    proc := { effect := fun _ _ => True, consulted := fun _ => false, applies := fun _ _ => true,
              enforce := id, law := oneRule },
    spawns := fun _ _ => True }

theorem tool_boundary_alone_fails :
    MeetsFour toolRulesOnly.tool {()} anything deny ∧ ¬ Holds toolRulesOnly {()} anything deny := by
  refine ⟨⟨fun _ h => absurd h (by simp [Reaches, toolRulesOnly]),
    fun _ h => absurd h (by simp [Reaches, toolRulesOnly]), fun _ h => h, oneRule_monotone,
    fun r _ => by cases r; decide⟩, fun h => ?_⟩
  have := (h {()} (Finset.Subset.refl _) ()).2 () trivial ⟨(), trivial, trivial⟩
  revert this
  decide

/-! ## 3. The reference code's law -/

/-- The reference code's law: each rule has its own decision, and the rules that apply combine by the strictest. -/
def strictest (dec : Rule → Decision) (S : Finset Rule) : Decision := S.sup dec

/-- Adding rules never loosens the decision: the law is monotone. -/
theorem strictest_monotone (dec : Rule → Decision) : Monotone (strictest dec) :=
  fun _ _ h => Finset.sup_mono h

/-- Alone, each rule decides what it says. -/
theorem strictest_single (dec : Rule → Decision) (r : Rule) : strictest dec {r} = dec r :=
  Finset.sup_singleton

/-- So a boundary whose law is the strictest, whose rules of R each say d or stricter, has a monotone law that decides
d: two of the four requirements, from the law alone. -/
theorem strictest_meets_law {B : Type*} {H : Harness B Eff Rule} {R : Finset Rule} {d : Decision}
    (dec : Rule → Decision) (hlaw : H.law = strictest dec) (hR : ∀ r ∈ R, d ≤ dec r) :
    Monotone H.law ∧ Decides H R d := by
  refine ⟨hlaw ▸ strictest_monotone dec, fun r hr => ?_⟩
  rw [hlaw, strictest_single]
  exact hR r hr

end Foundation
