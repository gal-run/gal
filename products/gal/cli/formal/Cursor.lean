/-
Cursor asks `gal` when its agent has finished: what `gal` may say then, and what `gal apply` may do to the file in which a person keeps hooks of their own. It is
written without looking at how `gal` does it.

Cursor sends what a hook says at the end as the next message of the person. So a message costs the person a turn of the model, and the agent takes it for their word.

Check it with: lean Cursor.lean
The cases for the tests, in cursor.txt: lean --run Cursor.lean
-/

/-! ## What may be said -/

/-- How the agent ended, in the words of Cursor. -/
inductive Status | completed | aborted | error
deriving DecidableEq

/-- What the rules of the project say about the change, the worst of it. `unknown`: nobody could tell, or not about all of it. -/
inductive Rules | none | hold | against | asks | unknown
deriving DecidableEq

/-- What the service says that the person chose. A finding is a text of a model, here a number. `elsewhere`: nothing was changed that the question is about.
`unclear`: there is no answer, whatever the reason. -/
inductive Review | unchosen | elsewhere | clear | finding (text : Nat) | unclear
deriving DecidableEq

structure Stop where
  status : Status
  /-- So many messages Cursor sent by itself since the person's last one. -/
  sent : Nat
  /-- Is anything different from the last commit? -/
  changed : Bool
  /-- Did `gal` say just this about just these files before? Once for the rules and once for the review. -/
  known : Bool × Bool := (false, false)
deriving DecidableEq

/-- All that `gal` can say. Each is a sentence that stands in the program. -/
inductive Sentence | against | asks | unknown | finding | unclear
deriving DecidableEq

def ofRules : Rules → Option Sentence
  | .none | .hold => none
  | .against => some .against
  | .asks => some .asks
  | .unknown => some .unknown

def ofReview : Review → Option Sentence
  | .unchosen | .elsewhere | .clear => none
  | .finding _ => some .finding
  | .unclear => some .unclear

/-- Is this a moment to look at the work? -/
def due (s : Stop) : Bool := s.status == .completed && s.sent == 0 && s.changed

def news (known : Bool) (say : Option Sentence) : List Sentence := if known then [] else say.toList

def answer (s : Stop) (r : Rules) (v : Review) : List Sentence :=
  if due s then news s.known.1 (ofRules r) ++ news s.known.2 (ofReview v) else []

/-- May anything of the work leave the computer? Where there is no answer, it may have left all the same. -/
def leaves (s : Stop) (v : Review) : Bool := due s && v != .unchosen && v != .elsewhere

/-- One message of the person is followed by one of `gal` at most. -/
theorem at_most_once (s : Stop) (r : Rules) (v : Review) (h : s.sent ≠ 0) : answer s r v = [] := by
  simp [answer, due, h]

/-- So whatever it says, the next time it says nothing, and the two don't go round for ever. -/
theorem it_ends (s : Stop) (r r' : Rules) (v v' : Review) (_ : answer s r v ≠ []) : answer { s with sent := s.sent + 1 } r' v' = [] :=
  at_most_once _ _ _ (Nat.succ_ne_zero _)

/-- Who stopped the agent doesn't want it to go on. -/
theorem only_when_done (s : Stop) (r : Rules) (v : Review) (h : s.status ≠ .completed) : answer s r v = [] := by
  simp [answer, due, h]

theorem not_without_a_change (s : Stop) (r : Rules) (v : Review) (h : s.changed = false) : answer s r v = [] := by
  simp [answer, due, h]

/-- What is wrong, and what nobody could look at, is said: silence never stands for an answer that there isn't. -/
theorem never_silent (s : Stop) (r : Rules) (v : Review) (now : due s = true) (new : s.known = (false, false))
    (bad : r = .against ∨ r = .asks ∨ r = .unknown ∨ v = .unclear ∨ ∃ t, v = .finding t) : answer s r v ≠ [] := by
  rcases bad with h | h | h | h | ⟨t, h⟩ <;> subst h <;> simp [answer, now, new, news, ofRules, ofReview]

theorem no_false_alarm (s : Stop) (r : Rules) (v : Review) (rules : r = .none ∨ r = .hold) (review : v = .unchosen ∨ v = .elsewhere ∨ v = .clear) :
    answer s r v = [] := by
  rcases rules with h | h <;> rcases review with g | g | g <;> subst h <;> subst g <;> simp [answer, news, ofRules, ofReview]

/-- The same about the same files is said once, also when the person goes on with something else. -/
theorem not_again (s : Stop) (r : Rules) (v : Review) (h : s.known = (true, true)) : answer s r v = [] := by
  simp [answer, news, h]

/-- What the model wrote changes nothing in the message, so none of it can speak as the person. -/
theorem no_word_of_the_model (s : Stop) (r : Rules) (t u : Nat) : answer s r (.finding t) = answer s r (.finding u) := by
  simp [answer, ofReview]

/-- Nothing leaves the computer unless the person chose a service. -/
theorem stays_here (s : Stop) : leaves s .unchosen = false := by
  simp [leaves]

/-! ## Who is heard

Several hooks can speak at the end, and Cursor sends only the last message. -/

def heard (all : List (Option Nat)) : Option Nat := (all.filterMap id).getLast?

/-- Ours stands first. So a hook of the person is heard whatever `gal` says. -/
theorem the_persons_own_is_heard (ours : Option Nat) (theirs : List (Option Nat)) (h : theirs.filterMap id ≠ []) :
    heard (ours :: theirs) = heard theirs := by
  cases found : theirs.filterMap id with
  | nil => exact absurd found h
  | cons a more => cases ours <;> simp [heard, found, List.getLast?_cons_cons]

/-! ## What happens to the file -/

abbrev Bytes := List Nat
def blank : Nat := 32
def comma : Nat := 44
/-- Our entry begins with it. -/
def brace : Nat := 123

/-- A file, cut behind the bracket into which ours goes. `space` stands between the bracket and what comes first, and `full` says whether the brackets hold
anything of the person. -/
structure File where
  before : Bytes
  space : Bytes
  rest : Bytes
  full : Bool

def File.bytes (f : File) : Bytes := f.before ++ (f.space ++ f.rest)

/-- What is put in, and nothing else. -/
def piece (ours : Bytes) (f : File) : Bytes := if f.full then f.space ++ ours ++ [comma] else ours

def put (ours : Bytes) (f : File) : Bytes := f.before ++ (piece ours f ++ (f.space ++ f.rest))

def takeOut (ours : Bytes) (f : File) (now : Bytes) : Bytes := now.take f.before.length ++ now.drop (f.before.length + (piece ours f).length)

/-- Every byte that was there is still there, in its order, and ours is in one place between them. -/
theorem every_byte_stays (ours : Bytes) (f : File) : ∃ a b, f.bytes = a ++ b ∧ put ours f = a ++ (piece ours f ++ b) :=
  ⟨f.before, f.space ++ f.rest, rfl, rfl⟩

/-- Taken out again, the file is as it was. -/
theorem and_comes_back (ours : Bytes) (f : File) : takeOut ours f (put ours f) = f.bytes := by
  simp [takeOut, put, File.bytes, List.drop_append]

/-- Where there was no list, `gal` makes one and leaves a blank on both sides of its entry. Nobody can take it for a list that the person had, empty or not. So
when the entry goes, it is known whether the list goes too. -/
theorem a_list_of_ours_is_known (entry space x y : Bytes) (white : ∀ b ∈ space, b ≠ brace) :
    blank :: (brace :: entry) ++ blank :: x ≠ (brace :: entry) ++ y ∧
    blank :: (brace :: entry) ++ blank :: x ≠ space ++ ((brace :: entry) ++ comma :: y) := by
  constructor
  · simp [blank, brace]
  · intro h
    match space, white with
    | [], _ => simp [blank, brace] at h
    | [a], _ => simp [blank, comma] at h
    | a :: b :: more, white =>
      have : brace = b := by simp at h; exact h.2.1
      exact white b (by simp) this.symm

/-! ## The cases for the tests -/

def Status.word : Status → String | .completed => "completed" | .aborted => "aborted" | .error => "error"
def Rules.word : Rules → String | .none => "none" | .hold => "hold" | .against => "against" | .asks => "asks" | .unknown => "unknown"
def Review.word : Review → String
  | .unchosen => "unchosen" | .elsewhere => "elsewhere" | .clear => "clear" | .finding _ => "finding" | .unclear => "unclear"
def Sentence.word : Sentence → String
  | .against => "against" | .asks => "asks" | .unknown => "unknown" | .finding => "finding" | .unclear => "unclear"

def main : IO Unit := do
  IO.println "# status sent changed rules review | leaves | said. Written by: lean --run Cursor.lean"
  for status in [Status.completed, .aborted, .error] do
    for sent in [0, 1, 5] do
      for changed in [true, false] do
        for r in [Rules.none, .hold, .against, .asks, .unknown] do
          for v in [Review.unchosen, .elsewhere, .clear, .finding 7, .unclear] do
            let s : Stop := { status, sent, changed }
            let said := String.join ((answer s r v).map fun one => " " ++ one.word)
            IO.println s!"{status.word} {sent} {changed} {r.word} {v.word} | {leaves s v} |{said}"
