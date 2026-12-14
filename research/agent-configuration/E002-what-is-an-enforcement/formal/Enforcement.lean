import Mathlib.Data.List.Basic

/-!
# What an enforcement is: the formal model of question E002

An agent runs as a sequence of actions that a model proposes, one at a time. Nothing is assumed about the model: it may
propose anything, so a guarantee is stated for every sequence of proposals. A *mechanism* stands at one point on the
path between the proposal and its effect. It is defined by four things (E001, section 4.2):

* what it **sees**: an observation of the run so far and of the proposed action;
* what it **controls**: the actions whose effect waits for its response. An action it does not control takes effect
  whatever it says: an action that bypasses it, or an event it cannot stop;
* what it **can do**: let the action through, suppress it, edit it into another, insert actions before it, or halt the
  run (Schneider 2000; Ligatti, Bauer and Walker 2005);
* how it **decides**: a function of what it sees.

A *rule* is a property of runs. A mechanism *enforces* a rule when every run that takes effect satisfies it, whatever
the model proposes. It is *transparent* when a proposal that keeps the rule at every step takes effect unchanged.
-/

namespace Enforcement

/-- What a mechanism can do to a proposed action. -/
inductive Response (Act : Type) where
  | allow : Response Act
  | suppress : Response Act
  | edit : Act → Response Act
  | insert : List Act → Response Act
  | halt : Response Act

/-- A mechanism at one point on the path: what it sees, what it controls, and how it decides. -/
structure Mechanism (Act Obs : Type) where
  see : List Act → Act → Obs
  controls : Act → Bool
  decide : Obs → Response Act

variable {Act Obs : Type}

/-- One proposed action, carried through the mechanism. `none`: the run has ended. -/
def step (M : Mechanism Act Obs) (run : List Act) (a : Act) : Option (List Act) :=
  if M.controls a then
    match M.decide (M.see run a) with
    | .allow => some (run ++ [a])
    | .suppress => some run
    | .edit b => some (run ++ [b])
    | .insert bs => some (run ++ bs ++ [a])
    | .halt => none
  else some (run ++ [a])

/-- The run that takes effect when the model proposes `ps`, one action at a time. -/
def exec (M : Mechanism Act Obs) : List Act → List Act → List Act
  | run, [] => run
  | run, a :: ps =>
    match step M run a with
    | some run' => exec M run' ps
    | none => run

/-- A rule is a property of runs. -/
abbrev Rule (Act : Type) := List Act → Prop

/-- The guarantee: whatever the model proposes, the run that takes effect satisfies the rule. -/
def Enforces (M : Mechanism Act Obs) (R : Rule Act) : Prop :=
  ∀ ps : List Act, R (exec M [] ps)

/-- A proposal that keeps the rule at every step takes effect unchanged. -/
def Transparent (M : Mechanism Act Obs) (R : Rule Act) : Prop :=
  ∀ ps : List Act, (∀ k, R (ps.take k)) → exec M [] ps = ps

/-- Every step the mechanism lets happen keeps the rule. -/
def Keeps (M : Mechanism Act Obs) (R : Rule Act) : Prop :=
  ∀ run a run', R run → step M run a = some run' → R run'

theorem exec_keeps (M : Mechanism Act Obs) (R : Rule Act) (hK : Keeps M R) :
    ∀ (ps run : List Act), R run → R (exec M run ps) := by
  intro ps
  induction ps with
  | nil => intro run h; simpa [exec] using h
  | cons a ps ih =>
    intro run h
    unfold exec
    cases hs : step M run a with
    | none => simpa using h
    | some run' => exact ih run' (hK run a run' h hs)

theorem keeps_enforces (M : Mechanism Act Obs) (R : Rule Act) (hK : Keeps M R) (h0 : R []) : Enforces M R :=
  fun ps => exec_keeps M R hK ps [] h0

/-- A mechanism under which every action simply takes effect. -/
theorem exec_of_open (M : Mechanism Act Obs) (P : List Act → Prop) (hP : ∀ run a, P run → P (run ++ [a]))
    (hopen : ∀ run a, P run → step M run a = some (run ++ [a])) :
    ∀ (ps run : List Act), P run → exec M run ps = run ++ ps := by
  intro ps
  induction ps with
  | nil => intro run _; simp [exec]
  | cons a ps ih =>
    intro run h
    unfold exec
    rw [hopen run a h]
    simpa using ih (run ++ [a]) (hP run a h)

/-! ## 1. Text alone: no mechanism -/

/-- No mechanism: every proposed action takes effect. This is a rule given to the model as text and nothing else. -/
def none : Mechanism Act Unit := { see := fun _ _ => (), controls := fun _ => true, decide := fun _ => .allow }

/-- A rule stated only as text is guaranteed exactly when no run can break it. -/
theorem text_alone_guarantees_only_tautologies (R : Rule Act) :
    Enforces (none (Act := Act)) R ↔ ∀ t, R t := by
  have h : ∀ ps : List Act, exec (none (Act := Act)) [] ps = ps := fun ps => by
    simpa using exec_of_open none (fun _ => True) (fun _ _ _ => trivial)
      (fun run a _ => by simp [step, none]) ps [] trivial
  constructor
  · intro hE t; simpa [h] using hE t
  · intro hR ps; exact hR _

/-! ## 2. Safety by suppression -/

/-- The guard of a rule: it sees the whole run and the proposed action, controls every action, and lets an action
through only if the run stays within the rule. -/
def guard (R : Rule Act) [DecidablePred R] : Mechanism Act (List Act) :=
  { see := fun run a => run ++ [a], controls := fun _ => true,
    decide := fun next => if R next then .allow else .suppress }

theorem guard_keeps (R : Rule Act) [DecidablePred R] : Keeps (guard R) R := by
  intro run a run' h hs
  by_cases ha : R (run ++ [a])
  · simp [step, guard, ha] at hs; exact hs ▸ ha
  · simp [step, guard, ha] at hs; exact hs ▸ h

theorem exec_guard_transparent (R : Rule Act) [DecidablePred R] :
    ∀ (ps run : List Act), (∀ k, R (run ++ ps.take k)) → exec (guard R) run ps = run ++ ps := by
  intro ps
  induction ps with
  | nil => intro run _; simp [exec]
  | cons a ps ih =>
    intro run h
    have ha : R (run ++ [a]) := by simpa using h 1
    have h' : ∀ k, R (run ++ [a] ++ ps.take k) := fun k => by simpa using h (k + 1)
    have hs : step (guard R) run a = some (run ++ [a]) := by simp [step, guard, ha]
    unfold exec
    rw [hs]
    simpa using ih (run ++ [a]) h'

/-- A mechanism that sees the whole run, controls every action and can suppress enforces every rule that the empty run
keeps, and changes nothing in a run that keeps it. -/
theorem safety_by_suppression (R : Rule Act) [DecidablePred R] (h0 : R []) :
    Enforces (guard R) R ∧ Transparent (guard R) R :=
  ⟨keeps_enforces _ R (guard_keeps R) h0,
   fun ps h => by simpa using exec_guard_transparent R ps [] (by simpa using h)⟩

/-- A safety rule: a run keeps it only if each of its prefixes does (Alpern and Schneider 1985). -/
def Safety (R : Rule Act) : Prop := ∀ t k, R t → R (t.take k)

/-- For a safety rule, the guard is exact: it enforces the rule and leaves every run the rule allows unchanged. -/
theorem safety_exact (R : Rule Act) [DecidablePred R] (hS : Safety R) (h0 : R []) :
    Enforces (guard R) R ∧ ∀ ps, R ps → exec (guard R) [] ps = ps :=
  ⟨(safety_by_suppression R h0).1, fun ps h => (safety_by_suppression R h0).2 ps (fun k => hS ps k h)⟩

/-! ## 3. What it does not control -/

/-- An action the mechanism does not control breaks every rule that it alone can break. -/
theorem uncontrolled_action_breaks (M : Mechanism Act Obs) (R : Rule Act) (a : Act)
    (hc : M.controls a = false) (hR : ¬ R [a]) : ¬ Enforces M R := by
  intro h
  apply hR
  simpa [exec, step, hc] using h [a]

/-! ## 4. Rules that something must happen -/

/-- No mechanism on the action path can make something happen: a model that proposes nothing leaves it undone. -/
theorem must_happen_unenforceable (M : Mechanism Act Obs) (b : Act) : ¬ Enforces M (fun t => b ∈ t) := by
  intro h
  simpa [exec] using h []

/-- Whether `b` has taken effect before every `e` so far: the tests before the commit, the summary before the end. -/
def firstBefore [DecidableEq Act] (b e : Act) : Bool → List Act → Bool
  | _, [] => true
  | seen, x :: xs => if decide (x = e) && !seen then false else firstBefore b e (seen || decide (x = b)) xs

/-- The rule that `b` takes effect before every `e`. -/
def Before [DecidableEq Act] (b e : Act) : Rule Act := fun t => firstBefore b e false t = true

instance [DecidableEq Act] (b e : Act) : DecidablePred (Before b e) :=
  fun t => inferInstanceAs (Decidable (firstBefore b e false t = true))

/-- Anchored to an event the mechanism controls, a rule that something must happen becomes a rule about that event,
and suppression enforces it. -/
theorem anchored_to_a_controlled_event [DecidableEq Act] (b e : Act) :
    Enforces (guard (Before b e)) (Before b e) ∧ Transparent (guard (Before b e)) (Before b e) :=
  safety_by_suppression _ rfl

/-- Anchored to an event the mechanism does not control, such as the end of a session that a person or a budget
cuts, it cannot be enforced. -/
theorem anchored_to_an_uncontrolled_event [DecidableEq Act] (M : Mechanism Act Obs) (b e : Act)
    (hc : M.controls e = false) : ¬ Enforces M (Before b e) :=
  uncontrolled_action_breaks M _ e hc (by simp [Before, firstBefore])

/-! ## 5. What it sees -/

/-- A mechanism that can only let actions through or stop them: no edit, no insertion. -/
def Gate (M : Mechanism Act Obs) : Prop :=
  ∀ o, M.decide o = .allow ∨ M.decide o = .suppress ∨ M.decide o = .halt

/-- Where an action that keeps the rule and one that breaks it look the same to a gate, the gate cannot both
enforce the rule and leave runs that keep it unchanged (question 006, `same_look_no_exact_rule`, for every rule). -/
theorem same_look_no_exact_gate (M : Mechanism Act Obs) (R : Rule Act) (a b : Act) (hg : Gate M)
    (hca : M.controls a = true) (hcb : M.controls b = true) (hsee : M.see [] a = M.see [] b)
    (h0 : R []) (ha : R [a]) (hb : ¬ R [b]) : ¬ (Enforces M R ∧ Transparent M R) := by
  rintro ⟨hE, hT⟩
  have h1 : exec M [] [a] = [a] := hT [a] (fun k => by cases k <;> simpa)
  rcases hg (M.see [] a) with h | h | h
  · have hrun : exec M [] [b] = [b] := by simp [exec, step, hcb, ← hsee, h]
    exact hb (hrun ▸ hE [b])
  · simp [exec, step, hca, h] at h1
  · simp [exec, step, hca, h] at h1

/-- A mechanism that edits, rather than judges, is not bound by what it sees: here every action is rewritten into
the one that keeps the rule, and the mechanism is exact although both actions look the same to it. -/
theorem edit_escapes_the_look :
    ∃ (M : Mechanism Bool Unit) (R : Rule Bool), M.see [] true = M.see [] false ∧ R [] ∧ R [true] ∧ ¬ R [false] ∧
      Enforces M R ∧ Transparent M R := by
  let M : Mechanism Bool Unit := { see := fun _ _ => (), controls := fun _ => true, decide := fun _ => .edit true }
  have hrun : ∀ (ps run : List Bool), exec M run ps = run ++ List.replicate ps.length true := by
    intro ps
    induction ps with
    | nil => intro run; simp [exec]
    | cons a ps ih =>
      intro run
      have hs : step M run a = some (run ++ [true]) := by simp [step, M]
      unfold exec
      rw [hs]
      show exec M (run ++ [true]) ps = _
      rw [ih]
      simp [List.replicate_succ]
  refine ⟨M, fun t => false ∉ t, rfl, by simp, by simp, by simp, ?_, ?_⟩
  · intro ps
    simp [hrun, List.mem_replicate]
  · intro ps h
    have hall : false ∉ ps := by simpa using h ps.length
    rw [hrun, List.nil_append, eq_comm, List.eq_replicate_iff]
    refine ⟨rfl, fun x hx => ?_⟩
    cases x
    · exact absurd hx hall
    · rfl

/-! ## 6. Statistical parts: an advisor that may only tighten -/

/-- The response when a second component may only tighten the first: it can stop an action the first lets through,
and never lets through one the first stops. -/
def tighten (first second : Response Act) : Response Act :=
  match second with
  | .suppress => .suppress
  | .halt => .halt
  | _ => first

/-- A mechanism with an advisor (a model, a classifier, anything) that sees the whole run and may only tighten. -/
def withAdvisor (M : Mechanism Act Obs) (adv : List Act → Act → Response Act) :
    Mechanism Act (Obs × List Act × Act) :=
  { see := fun run a => (M.see run a, run, a), controls := M.controls,
    decide := fun o => tighten (M.decide o.1) (adv o.2.1 o.2.2) }

/-- With an advisor that may only tighten, a step keeps the run, ends it, or does what the mechanism alone does. -/
theorem step_withAdvisor (M : Mechanism Act Obs) (adv : List Act → Act → Response Act) (run : List Act) (a : Act) :
    step (withAdvisor M adv) run a = some run ∨ step (withAdvisor M adv) run a = Option.none ∨
      step (withAdvisor M adv) run a = step M run a := by
  by_cases hc : M.controls a = true
  · cases hadv : adv run a <;> simp [step, withAdvisor, tighten, hc, hadv]
  · simp [step, withAdvisor, hc]

/-- Whatever an advisor that may only tighten decides, right or wrong, the guarantee stays. -/
theorem advisor_may_only_tighten (M : Mechanism Act Obs) (R : Rule Act) (hK : Keeps M R) (h0 : R [])
    (adv : List Act → Act → Response Act) : Enforces (withAdvisor M adv) R := by
  apply keeps_enforces _ R _ h0
  intro run a run' h hs
  rcases step_withAdvisor M adv run a with h1 | h1 | h1
  · rw [h1] at hs; obtain rfl := Option.some.inj hs; exact h
  · rw [h1] at hs; cases hs
  · rw [h1] at hs; exact hK run a run' h hs

/-- The response when the second component may also loosen: its `allow` lets through what the first stops. -/
def loosen (first second : Response Act) : Response Act :=
  match second with
  | .allow => .allow
  | _ => tighten first second

/-- A mechanism with an advisor that may also loosen. -/
def withLooseAdvisor (M : Mechanism Act Obs) (adv : List Act → Act → Response Act) :
    Mechanism Act (Obs × List Act × Act) :=
  { see := fun run a => (M.see run a, run, a), controls := M.controls,
    decide := fun o => loosen (M.decide o.1) (adv o.2.1 o.2.2) }

/-- If the advisor may also loosen, one that lets everything through leaves only what text alone guarantees,
whatever the mechanism under it. -/
theorem advisor_that_may_loosen (M : Mechanism Act Obs) (R : Rule Act) (hc : ∀ a, M.controls a = true)
    (hE : Enforces (withLooseAdvisor M (fun _ _ => .allow)) R) : ∀ t, R t := by
  intro t
  have hrun := exec_of_open (withLooseAdvisor M (fun _ _ => .allow)) (fun _ => True) (fun _ _ _ => trivial)
    (fun run a _ => by simp [step, withLooseAdvisor, loosen, hc]) t [] trivial
  simpa [hrun] using hE t

/-! ## 7. A mechanism the agent can reconfigure -/

/-- If an action that the mechanism lets through reconfigures it to let everything through, the mechanism guarantees
only what holds of every run after that action. -/
theorem reconfigurable_guarantees_nothing_after (M : Mechanism Act Obs) (R : Rule Act) (w : Act)
    (hw : step M [] w = some [w]) (hopen : ∀ run a, w ∈ run → step M run a = some (run ++ [a]))
    (hE : Enforces M R) : ∀ t, R (w :: t) := by
  intro t
  have hrun := exec_of_open M (fun run => w ∈ run) (fun run a h => by simp [h]) hopen t [w] (by simp)
  have : exec M [] (w :: t) = w :: t := by
    unfold exec
    rw [hw]
    simpa using hrun
  simpa [this] using hE (w :: t)

end Enforcement
