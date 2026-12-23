/-! Where configuration ends and context begins. Plain Lean 4, no library. The loop is the one of study 023: the latest event comes first. -/
variable {Event Input Output : Type}

/-- A configuration: what goes into the model, and what comes of its answer. -/
structure Configuration (Event Input Output : Type) where
  guidance : List Event → Input
  controls : List Event → Output → Event

/-- The history after n steps, from the history that the run began with. The model may answer differently at every step. -/
def history (c : Configuration Event Input Output) (model : Nat → Input → Output) (start : List Event) : Nat → List Event
  | 0 => start
  | n + 1 => c.controls (history c model start n) (model n (c.guidance (history c model start n))) :: history c model start n

/-- The context: all that the model receives at step n. -/
def context (c : Configuration Event Input Output) (model : Nat → Input → Output) (start : List Event) (n : Nat) : Input :=
  c.guidance (history c model start n)

/-- Priming: the context of the first step. -/
def priming (c : Configuration Event Input Output) (start : List Event) : Input := c.guidance start

/-! ## P1. Context is not a third property -/

/-- The context is the value of the guidance on what has happened. Who knows the configuration and the history knows the context. -/
theorem context_is_a_value (c : Configuration Event Input Output) (model : Nat → Input → Output) (start : List Event) (n : Nat) :
    context c model start n = c.guidance (history c model start n) := rfl

/-! ## P2. It varies, and the configuration doesn't -/

/-- If the guidance waits for something, one configuration gives different contexts. -/
theorem one_configuration_many_contexts (c : Configuration Event Input Output) (h h' : List Event) (waits : c.guidance h ≠ c.guidance h') :
    ∃ s s' : List Event, ∀ model : Nat → Input → Output, context c model s 0 ≠ context c model s' 0 := ⟨h, h', fun _ => waits⟩

/-- Two configurations with the same guidance and different controls give the same first context. So a context doesn't tell the configuration. -/
theorem one_context_many_configurations (g : List Event → Input) (k k' : List Event → Output → Event) (differ : k ≠ k') :
    ∃ c c' : Configuration Event Input Output, c ≠ c' ∧ ∀ (model : Nat → Input → Output) (s : List Event), context c model s 0 = context c' model s 0 :=
  ⟨⟨g, k⟩, ⟨g, k'⟩, fun h => differ (congrArg Configuration.controls h), fun _ _ => rfl⟩

/-! ## P3. Priming is its first value, and not all of it -/

theorem priming_is_the_first_context (c : Configuration Event Input Output) (model : Nat → Input → Output) (s : List Event) : context c model s 0 = priming c s := rfl

/-- The guidance waits for nothing: it says the same whatever has happened. -/
def Always (g : List Event → Input) : Prop := ∀ h h', g h = g h'

/-- Guidance that waits for nothing is known from its priming, at every step. -/
theorem priming_is_enough (c : Configuration Event Input Output) (always : Always c.guidance) (s : List Event) (model : Nat → Input → Output) (n : Nat) :
    context c model s n = priming c s := always _ _

/-- Only then. If the priming is the context at every history, the guidance waits for nothing. -/
theorem only_then (g : List Event → Input) (s : List Event) (h : ∀ x, g x = g s) : Always g := fun a b => (h a).trans (h b).symm

/-- Otherwise it isn't enough: for every guidance that waits there is another with the same priming and another context later. -/
theorem same_priming_other_guidance (g : List Event → Input) (s x : List Event) (waits : g x ≠ g s) :
    ∃ g' : List Event → Input, g' s = g s ∧ g' x ≠ g x := ⟨fun _ => g s, rfl, fun h => waits h.symm⟩

/-! ## P4. Context is the only way in which guidance acts -/

/-- If two configurations have the same controls and give the same context at every step, they give the same history, whatever the model. -/
theorem guidance_acts_through_context (c c' : Configuration Event Input Output) (model : Nat → Input → Output) (s : List Event) (same : c.controls = c'.controls)
    (contexts : ∀ n, context c model s n = context c' model s n) : ∀ n, history c model s n = history c' model s n := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih =>
    have h := contexts n
    simp only [context, ih] at h
    simp only [history, ih, same, h]

/-! ## P5. The line between the program and the configuration can't be seen in a run -/

/-- A program that reads a configuration file. -/
def configured {File : Type} (program : File → Configuration Event Input Output) (f : File) : Configuration Event Input Output := program f

/-- For every program and file there is a program that reads no file and gives the same run with every model. What was configuration is now code, and nobody who watches can tell. -/
theorem the_line_is_a_convention {File : Type} (program : File → Configuration Event Input Output) (f : File) :
    ∃ fixed : Unit → Configuration Event Input Output, ∀ (model : Nat → Input → Output) s n, history (configured program f) model s n = history (configured fixed ()) model s n :=
  ⟨fun _ => program f, fun _ _ _ => rfl⟩

/-! ## P6. What a run leaves behind -/

/-- A run that goes on from a history equals the run that was never interrupted. So a memory that is kept whole is history. -/
theorem to_go_on_is_one_run (c : Configuration Event Input Output) (model : Nat → Input → Output) (s : List Event) (k : Nat) :
    ∀ n, history c (fun i => model (k + i)) (history c model s k) n = history c model s (k + n) := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih => show _ :: _ = _ :: _; rw [ih]; rfl

/-- A new run that begins with nothing and is given the old history by its guidance and its controls equals the run that goes on. So the same memory can be written into the configuration of the next run. -/
def remembering (c : Configuration Event Input Output) (memory : List Event) : Configuration Event Input Output :=
  ⟨fun h => c.guidance (h ++ memory), fun h => c.controls (h ++ memory)⟩

theorem a_memory_can_be_configuration (c : Configuration Event Input Output) (model : Nat → Input → Output) (memory : List Event) :
    ∀ n, history (remembering c memory) model [] n ++ memory = history c model memory n := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih => simp only [history, remembering] at ih ⊢; simp only [List.cons_append, ih]

/-! ## P7. Transcript, context, session and memory are states

A property belongs to all runs of a configuration together. A state is what one run has at one moment. The transcript is `history`. The context is worked out from it by the guidance.
A session is the part of it that begins with some start. A memory is what is kept of it for the next session, which then begins with `keep h` instead of `h`. -/

/-- The transcript is no property: with one configuration, two models give two transcripts, as soon as an answer matters. -/
theorem a_transcript_is_a_state (c : Configuration Event Input Output) (s : List Event) (a b : Output) (matters : c.controls s a ≠ c.controls s b) :
    ∃ m m' : Nat → Input → Output, history c m s 1 ≠ history c m' s 1 := ⟨fun _ _ => a, fun _ _ => b, fun h => matters (List.cons.inj h).1⟩

/-- A context is no property either: if the guidance looks at what the answer did, two models give two contexts. -/
theorem a_context_is_a_state (c : Configuration Event Input Output) (s : List Event) (a b : Output) (looks : c.guidance (c.controls s a :: s) ≠ c.guidance (c.controls s b :: s)) :
    ∃ m m' : Nat → Input → Output, context c m s 1 ≠ context c m' s 1 := ⟨fun _ _ => a, fun _ _ => b, looks⟩

/-- What a memory drops is lost. If two pasts leave the same memory, the next session is the same after both, with every model. -/
theorem what_a_memory_drops_is_lost (c : Configuration Event Input Output) (keep : List Event → List Event) (h h' : List Event) (alike : keep h = keep h') (model : Nat → Input → Output) (n : Nat) :
    history c model (keep h) n = history c model (keep h') n := by rw [alike]

/-- A memory is enough if guidance and controls do the same with it as with the whole transcript, whatever comes after. Then the next session goes on as if there had been no break, with every model. -/
theorem a_memory_is_enough (c : Configuration Event Input Output) (keep : List Event → List Event) (h : List Event) (questions : ∀ l, c.guidance (l ++ keep h) = c.guidance (l ++ h))
    (consequences : ∀ l o, c.controls (l ++ keep h) o = c.controls (l ++ h) o) (model : Nat → Input → Output) (n : Nat) : ∃ new, history c model (keep h) n = new ++ keep h ∧ history c model h n = new ++ h := by
  induction n with
  | zero => exact ⟨[], rfl, rfl⟩
  | succ n ih =>
    obtain ⟨new, kept, whole⟩ := ih
    refine ⟨c.controls (new ++ h) (model n (c.guidance (new ++ h))) :: new, ?_, ?_⟩
    · simp only [history, kept, questions, consequences, List.cons_append]
    · simp only [history, whole, List.cons_append]

/-- Otherwise a model can show it: if an answer has another consequence with the memory than with the transcript, some model gives another next event. -/
theorem or_some_model_shows_it (c : Configuration Event Input Output) (keep : List Event → List Event) (h : List Event) (o : Output) (differ : c.controls (keep h) o ≠ c.controls h o) :
    ∃ model : Nat → Input → Output, (history c model (keep h) 1).head? ≠ (history c model h 1).head? := ⟨fun _ _ => o, fun e => differ (Option.some.inj e)⟩

/-! ## N. The ground for enforcement and for context engineering -/

/-- What happens when these answers are given, whoever gives them. The latest answer comes first. -/
def path (controls : List Event → Output → Event) (start : List Event) : List Output → List Event
  | [] => start
  | o :: os => controls (path controls start os) o :: path controls start os

/-- Every run is the path of some answers. -/
theorem a_run_is_a_path (c : Configuration Event Input Output) (model : Nat → Input → Output) (s : List Event) : ∀ n, ∃ os, history c model s n = path c.controls s os := by
  intro n
  induction n with
  | zero => exact ⟨[], rfl⟩
  | succ n ih => obtain ⟨os, h⟩ := ih; exact ⟨model n (c.guidance (history c model s n)) :: os, by simp only [history, path, h]⟩

/-- A history up to step n depends only on the answers before n. -/
theorem history_before (c : Configuration Event Input Output) (m m' : Nat → Input → Output) (s : List Event) : ∀ n, (∀ k, k < n → m k = m' k) → history c m s n = history c m' s n := by
  intro n
  induction n with
  | zero => exact fun _ => rfl
  | succ n ih => intro h; simp only [history, ih fun k hk => h k (Nat.lt_succ_of_lt hk), h n (Nat.lt_succ_self n)]

/-- For all answers there is a model that gives them, whatever the guidance says. -/
theorem some_model_gives [Inhabited Output] (os : List Output) : ∃ model : Nat → Input → Output, ∀ (c : Configuration Event Input Output) s, history c model s os.length = path c.controls s os := by
  induction os with
  | nil => exact ⟨fun _ _ => default, fun _ _ => rfl⟩
  | cons o os ih =>
    obtain ⟨m, hm⟩ := ih
    refine ⟨fun k i => if k = os.length then o else m k i, fun c s => ?_⟩
    have e : history c (fun k i => if k = os.length then o else m k i) s os.length = path c.controls s os := by
      rw [← hm c s]
      refine history_before c _ _ s _ fun k hk => ?_
      funext i
      simp [Nat.ne_of_lt hk]
    simp only [List.length_cons, history, path, e, ite_true]

/-- A rule is enforced if every run keeps it, whatever the model answers. -/
def Enforced (c : Configuration Event Input Output) (s : List Event) (rule : List Event → Prop) : Prop := ∀ (model : Nat → Input → Output) n, rule (history c model s n)

/-- N1. A rule is enforced exactly when no answers lead out of it. The guidance isn't in this condition. -/
theorem enforced_iff [Inhabited Output] (c : Configuration Event Input Output) (s : List Event) (rule : List Event → Prop) : Enforced c s rule ↔ ∀ os, rule (path c.controls s os) := by
  constructor
  · intro h os
    obtain ⟨m, hm⟩ := some_model_gives (Event := Event) (Input := Input) os
    rw [← hm c s]; exact h m _
  · intro h m n
    obtain ⟨os, e⟩ := a_run_is_a_path c m s n
    rw [e]; exact h os

theorem enforcement_needs_only_controls [Inhabited Output] (c c' : Configuration Event Input Output) (same : c.controls = c'.controls) (s : List Event) (rule : List Event → Prop) : Enforced c s rule ↔ Enforced c' s rule := by
  rw [enforced_iff, enforced_iff, same]

/-- N2. If some answers break a rule, no guidance can enforce it. -/
theorem guidance_enforces_nothing [Inhabited Output] (controls : List Event → Output → Event) (s : List Event) (rule : List Event → Prop) (os : List Output) (broken : ¬ rule (path controls s os)) :
    ∀ g : List Event → Input, ¬ Enforced ⟨g, controls⟩ s rule := fun g h => broken ((enforced_iff ⟨g, controls⟩ s rule).1 h os)

/-- N3. For the model that one has, guidance can make the difference. Here the model does what it reads, and the rule is that nothing but `true` happens. -/
theorem guidance_can_help : ∃ (controls : List Bool → Bool → Bool) (model : Nat → Bool → Bool) (rule : List Bool → Prop) (g g' : List Bool → Bool),
    (∀ n, rule (history ⟨g, controls⟩ model [] n)) ∧ ¬ ∀ n, rule (history ⟨g', controls⟩ model [] n) := by
  refine ⟨fun _ o => o, fun _ x => x, fun h => ∀ e ∈ h, e = true, fun _ => true, fun _ => false, ?_, ?_⟩
  · intro n
    induction n with
    | zero => simp [history]
    | succ n ih => simpa [history] using ih
  · intro h; simpa [history] using h 1

#print axioms context_is_a_value
#print axioms one_configuration_many_contexts
#print axioms one_context_many_configurations
#print axioms priming_is_the_first_context
#print axioms priming_is_enough
#print axioms only_then
#print axioms same_priming_other_guidance
#print axioms guidance_acts_through_context
#print axioms the_line_is_a_convention
#print axioms to_go_on_is_one_run
#print axioms a_memory_can_be_configuration
#print axioms a_transcript_is_a_state
#print axioms a_context_is_a_state
#print axioms what_a_memory_drops_is_lost
#print axioms a_memory_is_enough
#print axioms or_some_model_shows_it
#print axioms enforced_iff
#print axioms enforcement_needs_only_controls
#print axioms guidance_enforces_nothing
#print axioms guidance_can_help
