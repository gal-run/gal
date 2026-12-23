/-! An agent asks two things: the model and the world. Plain Lean 4, no library beside Lean's own.

The transcript holds, latest first, what the world was asked and what it answered. Guidance `g` makes the question to the model out of it, and controls `c` make
the question to the world out of the model's answer. -/
namespace World

variable {Text Answer Act Reply : Type}

/-- Everything that happened so far. -/
abbrev Transcript (Act Reply : Type) := List (Act × Reply)

/-- What somebody writes before the run. -/
structure Config (Text Answer Act Reply : Type) where
  g : Transcript Act Reply → Text
  c : Transcript Act Reply → Answer → Act

/-- What the world is asked next. -/
def asks (k : Config Text Answer Act Reply) (m : Text → Answer) (h : Transcript Act Reply) : Act := k.c h (m (k.g h))

/-- One step. The world knows everything that it was asked before. -/
def step (k : Config Text Answer Act Reply) (m : Text → Answer) (w : List Act → Reply) (h : Transcript Act Reply) : Transcript Act Reply :=
  (asks k m h, w (asks k m h :: h.map Prod.fst)) :: h

/-- `n` steps from a transcript. -/
def run (k : Config Text Answer Act Reply) (m : Text → Answer) (w : List Act → Reply) : Nat → Transcript Act Reply → Transcript Act Reply
  | 0, h => h
  | n + 1, h => run k m w n (step k m w h)

/-! ## T1 and T2. Four things, and none can be left out -/

/-- The four things and the start decide the whole run. -/
theorem four_things_decide (k k' : Config Text Answer Act Reply) (m m' : Text → Answer) (w w' : List Act → Reply) (h : Transcript Act Reply)
    (hg : k.g = k'.g) (hc : k.c = k'.c) (hm : m = m') (hw : w = w') (n : Nat) : run k m w n h = run k' m' w' n h := by
  cases k; cases k'; simp_all

/-- An agent on yes and no that passes everything on: guidance gives `true`, the model says it back, the controls let it through, and so does the world. -/
def plain : Config Bool Bool Bool Bool := { g := fun _ => true, c := fun _ a => a }

/-- Each of the four alone makes another run, with the other three unchanged. -/
theorem none_can_be_left_out :
    run { plain with g := fun _ => false } id (·.headD true) 1 [] ≠ run plain id (·.headD true) 1 [] ∧
    run { plain with c := fun _ _ => false } id (·.headD true) 1 [] ≠ run plain id (·.headD true) 1 [] ∧
    run plain (!·) (·.headD true) 1 [] ≠ run plain id (·.headD true) 1 [] ∧
    run plain id (fun _ => false) 1 [] ≠ run plain id (·.headD true) 1 [] := by decide

/-! ## T3. The world adds no property -/

/-- Two configurations that do the same at every transcript, with every model and in every world. -/
def Same (k k' : Config Text Answer Act Reply) : Prop := ∀ m w h, step k m w h = step k' m w h

/-- That holds exactly when the controls ask the world the same whatever the model answers, and the guidance is the same wherever the answer matters. -/
theorem same_iff [Inhabited Reply] (k k' : Config Text Answer Act Reply) :
    Same k k' ↔ ∀ h, (∀ a, k.c h a = k'.c h a) ∧ ((∃ a b, k.c h a ≠ k.c h b) → k.g h = k'.g h) := by
  constructor
  · intro same h
    have acts : ∀ m : Text → Answer, k.c h (m (k.g h)) = k'.c h (m (k'.g h)) := fun m => by
      have e := same m (fun _ => default) h
      simp only [step, List.cons.injEq, Prod.mk.injEq] at e
      exact e.1.1
    have controls : ∀ a, k.c h a = k'.c h a := fun a => acts (fun _ => a)
    refine ⟨controls, fun ⟨a, b, differ⟩ => Classical.byContradiction fun other => differ ?_⟩
    classical
    have e := acts (fun x => if x = k.g h then a else b)
    simp only [ite_true, ite_eq_right (Ne.symm other)] at e
    exact e.trans (controls b).symm
  · intro both m w h
    have act : asks k m h = asks k' m h := by
      by_cases matters : ∃ a b, k.c h a ≠ k.c h b
      · simp only [asks, (both h).1, (both h).2 matters]
      · have all : ∀ a b, k.c h a = k.c h b := fun a b => Classical.byContradiction fun no => matters ⟨a, b, no⟩
        simp only [asks]; rw [all (m (k.g h)) (m (k'.g h)), (both h).1]
    simp only [step, act]

/-- So one world shows as much as all of them: whoever looks for a difference between two configurations has to change the model and never the world. -/
theorem one_world_is_enough [Inhabited Reply] (k k' : Config Text Answer Act Reply) (w : List Act → Reply) :
    Same k k' ↔ ∀ m h, step k m w h = step k' m w h := by
  constructor
  · exact fun same m h => same m w h
  · intro one m w' h
    have e := one m h
    simp only [step, List.cons.injEq, Prod.mk.injEq] at e
    simp only [step, e.1.1]

/-! ## T4. The transcript is all that a run needs to go on -/

theorem run_step (k : Config Text Answer Act Reply) (m : Text → Answer) (w : List Act → Reply) (n : Nat) (h : Transcript Act Reply) :
    run k m w n (step k m w h) = step k m w (run k m w n h) := by
  induction n generalizing h with
  | zero => rfl
  | succ n ih => simp only [run, ih]

/-- Stop anywhere, keep only the transcript, and go on: it is the same as if nobody had stopped. -/
theorem the_transcript_is_enough (k : Config Text Answer Act Reply) (m : Text → Answer) (w : List Act → Reply) (n j : Nat) (h : Transcript Act Reply) :
    run k m w (n + j) h = run k m w j (run k m w n h) := by
  induction n generalizing h with
  | zero => simp [run]
  | succ n ih => rw [Nat.succ_add]; simp only [run, ih]

/-- And it can't be done without: the same four things go on differently from two transcripts. -/
theorem the_transcript_is_needed :
    let k : Config Bool Bool Bool Bool := { g := fun h => h.isEmpty, c := fun _ a => a }
    (step k id (·.headD true) []).head? ≠ (step k id (·.headD true) [(true, true)]).head? := by decide

/-! ## T5. A clock, chance and other agents are the world -/

/-- A world with a clock and a row of dice is a world: it knows how often it was asked. -/
theorem clock_and_chance_are_the_world (reply : (time : Nat) → (dice : Nat → Bool) → List Act → Reply) (dice : Nat → Bool) (k : Config Text Answer Act Reply) (m : Text → Answer) :
    ∃ w : List Act → Reply, ∀ h, step k m w h = (asks k m h, reply (h.length + 1) dice (asks k m h :: h.map Prod.fst)) :: h :=
  ⟨fun acts => reply acts.length dice acts, fun h => by simp [step]⟩

/-- Another agent, with a configuration, a model and a world of its own, is the world too. It is asked with an act and works for `n` steps from there. -/
theorem another_agent_is_the_world {T A D R : Type} (k' : Config T A D R) (m' : T → A) (w' : List D → R) (n : Nat) (task : List Act → Transcript D R) (says : Transcript D R → Reply)
    (k : Config Text Answer Act Reply) (m : Text → Answer) :
    ∃ w : List Act → Reply, ∀ h, step k m w h = (asks k m h, says (run k' m' w' n (task (asks k m h :: h.map Prod.fst)))) :: h :=
  ⟨fun acts => says (run k' m' w' n (task acts)), fun _ => rfl⟩

end World

#print axioms World.four_things_decide
#print axioms World.none_can_be_left_out
#print axioms World.same_iff
#print axioms World.one_world_is_enough
#print axioms World.run_step
#print axioms World.the_transcript_is_enough
#print axioms World.the_transcript_is_needed
#print axioms World.clock_and_chance_are_the_world
#print axioms World.another_agent_is_the_world
