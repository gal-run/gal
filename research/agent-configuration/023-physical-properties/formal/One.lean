import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Fintype.BigOperators
/-
Is there one thing under guidance and controls?

`Properties.lean` starts with the two. Here they aren't assumed. An agent is anything that makes behaviour out of a model. The only assumption is that at each moment it asks the model one question.
Guidance and controls then follow, and they are the two ends of that question: what is asked, and what comes of each answer.
-/
variable {Past Event Input Output Outcome : Type*}

/-- What an agent with this guidance and these controls does at a moment. -/
def act (input : Past → Input) (effect : Past → Output → Outcome) (model : Input → Output) (past : Past) : Outcome := effect past (model (input past))

/-- At each moment there is one input so that only the model's answer to it counts. -/
def AsksOnce (agent : (Input → Output) → Past → Outcome) : Prop := ∀ past, ∃ x, ∀ m m' : Input → Output, m x = m' x → agent m past = agent m' past

/-- An agent asks one question at each moment exactly when it is a pair of guidance and controls. -/
theorem one_question_has_two_ends (agent : (Input → Output) → Past → Outcome) : AsksOnce agent ↔ ∃ input effect, agent = act input effect := by
  constructor
  · intro h
    choose input same using h
    exact ⟨input, fun past o => agent (fun _ => o) past, funext fun m => funext fun past => same past m (fun _ => m (input past)) rfl⟩
  · rintro ⟨input, effect, rfl⟩ past
    exact ⟨input past, fun m m' h => by simp only [act, h]⟩

/-- The controls are determined completely by what the agent does with every model. -/
theorem the_controls_are_determined (input input' : Past → Input) (effect effect' : Past → Output → Outcome) (same : act input effect = act input' effect') : effect = effect' :=
  funext fun past => funext fun o => congrFun (congrFun same fun _ => o) past

/-- The guidance is determined at every moment at which the answer matters. -/
theorem the_guidance_is_determined (input input' : Past → Input) (effect effect' : Past → Output → Outcome) (same : act input effect = act input' effect') (past : Past) (a b : Output)
    (matters : effect past a ≠ effect past b) : input past = input' past := by
  classical
  by_contra differ
  have e := the_controls_are_determined _ _ _ _ same
  have s := congrFun (congrFun same fun x => if x = input past then a else b) past
  simp only [act, ite_true, ite_eq_right (Ne.symm differ), ← e] at s
  exact matters s

/-- The assumption is needed. An agent that needs two answers at once isn't one step. It is two. -/
theorem two_questions_are_not_one : ∃ agent : (Bool → Bool) → Unit → Bool, ¬ ∃ input effect, agent = act input effect := by
  refine ⟨fun m _ => m true && m false, fun ⟨input, effect, h⟩ => ?_⟩
  have both := congrFun (congrFun h fun _ => true) ()
  have one := congrFun (congrFun h fun x => x == input ()) ()
  cases e : input () <;> simp_all [act]

/-- So a configuration is one function: at each moment, a question and what comes of each answer. There are (X * S ^ O) ^ T of them. -/
theorem one_choice_at_each_moment [Fintype Past] [Fintype Input] [Fintype Output] [Fintype Outcome] [DecidableEq Past] [DecidableEq Output] :
    Fintype.card (Past → Input × (Output → Outcome)) = (Fintype.card Input * Fintype.card Outcome ^ Fintype.card Output) ^ Fintype.card Past ∧
    Fintype.card ((Past → Input) × (Past → Output → Outcome)) = Fintype.card (Past → Input × (Output → Outcome)) := by
  simp [mul_pow]

/-! ## Is one of the two ends enough? -/

/-- The loop. The latest event comes first. -/
def go (input : List Event → Input) (effect : List Event → Output → Event) (model : ℕ → Input → Output) : ℕ → List Event
  | 0 => []
  | n + 1 => effect (go input effect model n) (model n (input (go input effect model n))) :: go input effect model n

/-- A guidance that only hands on what the last step left, and at the beginning the first input. -/
def handOn (first : Input) : List (Event × Input) → Input
  | [] => first
  | (_, x) :: _ => x

/-- Everything but the first input can be left to the controls: each step also leaves what goes in next. The run and all inputs are the same, with every model. -/
theorem guidance_can_be_left_by_the_step_before (input : List Event → Input) (effect : List Event → Output → Event) :
    ∃ effect' : List (Event × Input) → Output → Event × Input, ∀ (model : ℕ → Input → Output) n,
      (go (handOn (input [])) effect' model n).map Prod.fst = go input effect model n ∧ handOn (input []) (go (handOn (input [])) effect' model n) = input (go input effect model n) := by
  refine ⟨fun past o => (effect (past.map Prod.fst) o, input (effect (past.map Prod.fst) o :: past.map Prod.fst)), fun model n => ?_⟩
  induction n with
  | zero => exact ⟨rfl, rfl⟩
  | succ n ih =>
    have e : (go (handOn (input [])) (fun past o => (effect (past.map Prod.fst) o, input (effect (past.map Prod.fst) o :: past.map Prod.fst))) model (n + 1)).map Prod.fst = go input effect model (n + 1) := by
      simp only [go, List.map_cons, ih.1, ih.2]
    refine ⟨e, ?_⟩
    rw [← e]; rfl

/-- The first input can't be left to them: two agents with the same controls can differ in it, and in what they do. -/
theorem the_first_input_is_needed : ∃ (effect : List Bool → Bool → Bool) (model : ℕ → Bool → Bool), go (fun _ => true) effect model 1 ≠ go (fun _ => false) effect model 1 :=
  ⟨fun _ o => o, fun _ x => x, by simp [go]⟩

/-- And controls can't be left to the guidance: whatever goes in, every outcome that the controls permit happens with some model. -/
theorem no_guidance_removes_an_outcome (input : Past → Input) (effect : Past → Output → Outcome) (past : Past) (o : Output) : ∃ model, act input effect model past = effect past o :=
  ⟨fun _ => o, rfl⟩

#print axioms one_question_has_two_ends
#print axioms the_controls_are_determined
#print axioms the_guidance_is_determined
#print axioms two_questions_are_not_one
#print axioms one_choice_at_each_moment
#print axioms guidance_can_be_left_by_the_step_before
#print axioms the_first_input_is_needed
#print axioms no_guidance_removes_an_outcome
