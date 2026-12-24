import Lean.Data.Json
/-! The rules of the form as a program, and what is proved about that same program. Plain Lean 4, no library beside Lean's own.

`lean --run Follow.lean CASES.json` says what the rules make of each case. The latest event comes first, as in Context.lean. How a name is matched to a pattern
is a parameter of the rules (`Reader`), so the theorems hold for every way to match. -/
namespace Follow

/-! ## The rules -/

/-- Yes, no, or none if it can't be known. -/
abbrev Know := Option Bool

/-- False if one part is false, not known if one can't be known, else true. -/
def allOf (l : List Know) : Know := if some false ∈ l then some false else if none ∈ l then none else some true

/-- True if either is true, not known if one can't be known, else false. -/
def either : Know → Know → Know
  | some true, _ => some true
  | _, some true => some true
  | none, _ => none
  | _, none => none
  | _, _ => some false

structure Event where
  who : String
  effect : Option String := none
  target : Option String := none
  result : Option String := none
  /-- What the action itself holds: the text that it writes, or the command. -/
  text : Option String := none
  allowed : Bool := true
  /-- It belongs to the action that comes after it. -/
  part : Bool := false

/-- `strange` says that it has a word that this reader doesn't know. -/
structure Pattern where
  who : Option String := none
  effect : Option String := none
  target : Option String := none
  result : Option String := none
  text : Option String := none
  strange : Bool := false

structure Reader where
  fits : String → String → Bool
  finds : String → String → Bool

def Event.harness (e : Event) : Bool := e.who == "harness"

/-- The parts of a pattern that this event answers. -/
def answers (r : Reader) (p : Pattern) (e : Event) (unknown : Bool) : List Know :=
  (p.who.map fun w => some (w == e.who)).toList ++ (p.effect.map fun x => some (some x == e.effect)).toList
    ++ (match p.target, e.target with
      | some t, some at' => [some (r.fits t at')]
      | some _, none => if unknown then [] else [some false]
      | none, _ => [])
    ++ (match p.result, e.result with
      | some t, some got => [some (r.finds t got)]
      | _, _ => [])
    ++ (p.text.map fun t => some (e.text.any (r.finds t))).toList

/-- Something that the pattern asks for can't be seen in the event, though it should be there. -/
def unseen (p : Pattern) (e : Event) : Bool :=
  (p.result.isSome && e.result.isNone) || (p.target.isSome && e.target.isNone && !e.harness && !(e.effect == some "say" || e.effect == some "prompt"))

/-- Is the event like the pattern? -/
def like (r : Reader) (p : Pattern) (e : Event) : Know :=
  let unknown := p.strange || unseen p e
  allOf ((if unknown then [none] else []) ++ answers r p e unknown)

/-- Is one of the events like the pattern? -/
def oneLike (r : Reader) (p : Pattern) (l : List Event) : Know := l.foldr (fun e k => either (like r p e) k) (some false)

/-- Is the last action still going on? Then its last event says that it is only a part. -/
def goesOn : List Event → Bool
  | [] => false
  | e :: past => if e.harness then goesOn past else e.part

/-- The last action with all its parts, and what the harness did since then. -/
def lastAction : List Event → List Event
  | [] => []
  | e :: past => if e.harness || goesOn past then e :: lastAction past else [e]

/-- Before everything else, the harness starts. -/
def start : Event := { who := "harness", effect := some "start", result := some "" }

inductive Decision | allow | ask | deny
  deriving DecidableEq, Repr

def Decision.level : Decision → Nat | .allow => 0 | .ask => 1 | .deny => 2

inductive Then
  | say
  /-- set, replace or perform -/
  | other
  /-- none: its program didn't answer -/
  | decide (d : Option Decision)
  /-- no word that this reader knows, or more than one -/
  | strange

structure Item where
  after : Option Pattern := none
  just : Option Pattern := none
  events : Option Nat := none
  program : Option String := none
  strange : Bool := false
  on : Option Pattern := none
  does : Then

/-- What the program that an item names says about the whole past. -/
abbrev Programs := String → List Event → Know

/-- All that an item has to know about the past. -/
structure State where
  after : Know
  just : Know
  goesOn : Bool
  steps : Nat

/-- What an item says, from what it knows about the past. -/
def says (r : Reader) (i : Item) (s : State) (asked : Know) (now : Option Event) : Know :=
  allOf ((if i.strange then [none] else []) ++ (i.after.map fun _ => s.after).toList ++ (i.just.map fun _ => s.just).toList
    ++ (i.events.map fun n => some (decide (n ≤ s.steps))).toList ++ (i.program.map fun _ => asked).toList
    ++ (i.on.map fun p => (now.map (like r { p with who := some (p.who.getD "model") })).getD none).toList)

/-- What is true of a past, read off the whole of it. -/
def stateOf (r : Reader) (i : Item) (past : List Event) : State :=
  let allowed := past.filter (·.allowed)
  { after := (i.after.map (oneLike r · allowed)).getD none
    just := (i.just.map (oneLike r · (lastAction (allowed ++ [start])))).getD none
    goesOn := goesOn (allowed ++ [start])
    steps := (past.filter (!·.part)).length }

/-- Does the item apply here? This is the definition of study 024. -/
def applies (r : Reader) (programs : Programs) (i : Item) (past : List Event) (now : Option Event) : Know :=
  says r i (stateOf r i past) ((i.program.map (programs · past)).getD none) now

def vote (sure : Know) : Then → Decision
  | .say => .allow
  | .other => if sure = none then .deny else .allow
  | .strange => if sure = some false then .allow else .deny
  | .decide d => if sure = some false then .allow else d.getD .deny

def stricter (a b : Decision) : Decision := if a.level ≤ b.level then b else a

/-- The strictest of all votes. -/
def strictest (votes : List Decision) : Decision := votes.foldr stricter .allow

def decision (r : Reader) (programs : Programs) (items : List Item) (past : List Event) (now : Option Event) : Decision :=
  strictest (items.map fun i => vote (applies r programs i past now) i.does)

/-! ## R1 and R2. The past fits into a small state -/

/-- The state after one more event, from the state before it and the event alone. -/
def next (r : Reader) (i : Item) (s : State) (e : Event) : State :=
  let steps := if e.part then s.steps else s.steps + 1
  if e.allowed then
    { after := (i.after.map fun p => either (like r p e) s.after).getD none
      just := (i.just.map fun p => if e.harness || s.goesOn then either (like r p e) s.just else either (like r p e) (some false)).getD none
      goesOn := if e.harness then s.goesOn else e.part
      steps }
  else { s with steps }

/-- R2. The next state depends on the state and the new event, and on nothing else of the past. -/
theorem the_next_state (r : Reader) (i : Item) (past : List Event) (e : Event) : stateOf r i (e :: past) = next r i (stateOf r i past) e := by
  cases ha : e.allowed <;> cases hp : e.part <;> cases h1 : i.after <;> cases h2 : i.just <;> cases hh : e.harness <;>
    cases hg : goesOn (past.filter (·.allowed) ++ [start]) <;> simp [stateOf, next, ha, hp, h1, h2, hh, hg, oneLike, lastAction, goesOn]

/-- The state of a session: it starts, and each event moves it on. -/
def carried (r : Reader) (i : Item) : List Event → State
  | [] => stateOf r i []
  | e :: past => next r i (carried r i past) e

/-- R1. Whoever carries the state knows what an item says without the history. Only a program that an item names gets the whole past. -/
theorem the_state_is_enough (r : Reader) (programs : Programs) (i : Item) (past : List Event) (now : Option Event) :
    applies r programs i past now = says r i (carried r i past) ((i.program.map (programs · past)).getD none) now := by
  have h : ∀ past, stateOf r i past = carried r i past := fun past => by
    induction past with
    | nil => rfl
    | cons e past ih => rw [the_next_state, ih, carried]
  rw [applies, h]

/-! ## R3 to R5. The strictest wins -/

theorem level_stricter (a b : Decision) : (stricter a b).level = max a.level b.level := by cases a <;> cases b <;> rfl

theorem level_inj {a b : Decision} (h : a.level = b.level) : a = b := by cases a <;> cases b <;> first | rfl | cases h

theorem strictest_le (votes : List Decision) (n : Nat) : (strictest votes).level ≤ n ↔ ∀ v ∈ votes, v.level ≤ n := by
  induction votes with
  | nil => simp [strictest, Decision.level]
  | cons v votes ih =>
    have : (strictest (v :: votes)).level = max v.level (strictest votes).level := level_stricter _ _
    rw [this, Nat.max_le, ih]; simp

/-- R3. One refusal is enough, whatever the other items say. -/
theorem one_refusal_is_enough (r : Reader) (programs : Programs) (items : List Item) (past : List Event) (now : Option Event) (i : Item) (h : i ∈ items)
    (no : vote (applies r programs i past now) i.does = .deny) : decision r programs items past now = .deny := by
  have := (strictest_le (items.map fun i => vote (applies r programs i past now) i.does) _).mp (Nat.le_refl _) _ (List.mem_map_of_mem h)
  rw [no] at this
  apply level_inj
  have top : (decision r programs items past now).level ≤ 2 := by cases decision r programs items past now <;> decide
  exact Nat.le_antisymm top this

/-- R4. Another item never makes anything looser. -/
theorem another_item_never_loosens (r : Reader) (programs : Programs) (items more : List Item) (past : List Event) (now : Option Event) :
    (decision r programs items past now).level ≤ (decision r programs (items ++ more) past now).level := by
  rw [decision, strictest_le]
  intro v hv
  refine (strictest_le _ _).mp (Nat.le_refl _) v ?_
  rw [List.map_append]; exact List.mem_append_left _ hv

/-- R5. The order in which the items stand doesn't matter. -/
theorem order_is_no_matter (r : Reader) (programs : Programs) (items items' : List Item) (past : List Event) (now : Option Event) (h : ∀ i, i ∈ items ↔ i ∈ items') :
    decision r programs items past now = decision r programs items' past now := by
  apply level_inj
  apply Nat.le_antisymm <;> rw [decision, strictest_le] <;> intro v hv <;> refine (strictest_le _ _).mp (Nat.le_refl _) v ?_ <;>
    obtain ⟨i, hi, rfl⟩ := List.mem_map.mp hv
  · exact List.mem_map_of_mem ((h i).mp hi)
  · exact List.mem_map_of_mem ((h i).mpr hi)

/-! ## R6. What the reader doesn't know never makes anything looser -/

/-- One answer knows less than another: where it knows something, both say the same. -/
def Less (a b : Know) : Prop := a = none ∨ a = b

theorem less_votes_stricter {a b : Know} (h : Less a b) (t : Then) : (vote b t).level ≤ (vote a t).level := by
  rcases h with rfl | rfl
  · cases t with
    | say => simp [vote]
    | other => simp only [vote]; split <;> simp [Decision.level]
    | strange => simp only [vote]; split <;> simp [Decision.level]
    | decide d => simp only [vote]; split <;> simp [Decision.level]
  · exact Nat.le_refl _

theorem allOf_eq_false (l : List Know) : allOf l = some false ↔ some false ∈ l := by
  unfold allOf; split
  · simp_all
  · split <;> simp_all

theorem allOf_eq_true (l : List Know) : allOf l = some true ↔ ∀ k ∈ l, k = some true := by
  unfold allOf; split
  · rename_i h; simp only [Option.some.injEq, Bool.false_eq_true, false_iff]; intro all; have := all _ h; simp at this
  · split
    · rename_i h; simp only [reduceCtorEq, false_iff]; intro all; have := all _ h; simp at this
    · rename_i h1 h2; simp only [true_iff]; intro k hk
      cases k with
      | none => exact absurd hk h2
      | some b => cases b with
        | false => exact absurd hk h1
        | true => rfl

/-- To drop answers and add that something can't be known is to know less. -/
theorem fewer_answers_know_less {l l' : List Know} (h : ∀ k ∈ l, k ∈ l') : Less (allOf (none :: l)) (allOf l') := by
  by_cases hf : some false ∈ l
  · right; rw [(allOf_eq_false _).mpr (List.mem_cons_of_mem _ hf), (allOf_eq_false _).mpr (h _ hf)]
  · left; unfold allOf; simp [hf]

/-- A pattern with a word of tomorrow tells today's reader less than the same pattern without it. -/
theorem a_strange_word_tells_less (r : Reader) (p : Pattern) (e : Event) : Less (like r { p with strange := true } e) (like r { p with strange := false } e) := by
  have key : ∀ k ∈ answers r p e true, k ∈ (if unseen p e then [none] else []) ++ answers r p e (unseen p e) := by
    intro k hk
    apply List.mem_append_right
    simp only [answers, List.mem_append] at hk ⊢
    rcases hk with (((h | h) | h) | h) | h
    · exact .inl (.inl (.inl (.inl h)))
    · exact .inl (.inl (.inl (.inr h)))
    · left; left; right; revert h; cases p.target <;> cases e.target <;> simp
    · exact .inl (.inr h)
    · exact .inr h
  simpa [like, answers, unseen] using fewer_answers_know_less key

/-- R6, for the action that an item is about. An agent of today that reads a word of tomorrow there is at least as strict as one that knows the word and finds it true. -/
theorem a_strange_word_never_loosens (r : Reader) (programs : Programs) (i : Item) (p : Pattern) (past : List Event) (now : Event) (more : List Item) :
    (decision r programs ({ i with on := some { p with strange := false } } :: more) past (some now)).level ≤
      (decision r programs ({ i with on := some { p with strange := true } } :: more) past (some now)).level := by
  have front : ∀ (a b : Know) (l : List Know), Less a b → Less (allOf (l ++ [a])) (allOf (l ++ [b])) := by
    intro a b l h
    rcases h with rfl | rfl
    · by_cases hf : some false ∈ l
      · right; rw [(allOf_eq_false _).mpr (List.mem_append_left _ hf), (allOf_eq_false _).mpr (List.mem_append_left _ hf)]
      · left; unfold allOf; simp [hf]
    · exact .inr rfl
  have one : Less (applies r programs { i with on := some { p with strange := true } } past (some now)) (applies r programs { i with on := some { p with strange := false } } past (some now)) := by
    simp only [applies, says, stateOf, Option.map_some, Option.toList_some, Option.getD_some]
    exact front _ _ _ (a_strange_word_tells_less r { p with who := some (p.who.getD "model") } now)
  have split (j : Item) : (decision r programs (j :: more) past (some now)).level = max (vote (applies r programs j past (some now)) j.does).level (decision r programs more past (some now)).level := level_stricter _ _
  rw [split, split]
  exact Nat.max_le.mpr ⟨Nat.le_trans (less_votes_stricter one i.does) (Nat.le_max_left _ _), Nat.le_max_right _ _⟩

/-! ## The cases -/
open Lean

inductive Sign
  | any | star | is (c : Char)
  | oneOf (no : Bool) (chars : List Char)

def among (c : Char) : List Char → Bool
  | a :: '-' :: b :: more => (a ≤ c && c ≤ b) || among c more
  | a :: more => a == c || among c more
  | [] => false

partial def signs : List Char → List Sign
  | [] => []
  | '*' :: l => .star :: signs l
  | '?' :: l => .any :: signs l
  | '[' :: l =>
    let (no, body) := match l with | '!' :: b => (true, b) | b => (false, b)
    -- A bracket right after the first one is one of the characters.
    let first := body.take 1
    let inside := (body.drop 1).takeWhile (· ≠ ']')
    if body.length ≤ 1 + inside.length then .is '[' :: signs l else .oneOf no (first ++ inside) :: signs (body.drop (2 + inside.length))
  | c :: l => .is c :: signs l

partial def fit : List Sign → List Char → Bool
  | [], l => l.isEmpty
  | .star :: s, l => fit s l || (match l with | _ :: more => fit (.star :: s) more | [] => false)
  | _, [] => false
  | .any :: s, _ :: l => fit s l
  | .is a :: s, c :: l => a == c && fit s l
  | .oneOf no chars :: s, c :: l => (among c chars != no) && fit s l

/-- One name for each place. -/
def place (t : String) : String :=
  "/".intercalate ((t.splitOn "/").foldl (fun l p => if p = "" || p = "." then l else if p = ".." then l.dropLast else l ++ [p]) [])

/-- The few text patterns that the cases use. -/
def finds (p t : String) : Bool :=
  match p with
  | "fail" => (t.splitOn "fail").length > 1
  | "^ok$" => t == "ok" || t == "ok\n"
  | "o|x" => t.any fun c => c = 'o' || c = 'x'
  | "^failed" => t.startsWith "failed"
  | _ => panic! s!"a pattern that isn't in the list: {p}"

def reader : Reader := { fits := fun p t => fit (signs (place p).toList) t.toList, finds }

/-- As in cases.py: one says yes at every second step, one says something else, and the others aren't there or fail. -/
def programs : Programs := fun name past => if name = "is-it-late" then some (past.length % 2 == 0) else none

def keys : Json → List String | .obj o => o.toList.map (·.1) | _ => []
def get (j : Json) (k : String) : Option Json := (j.getObjVal? k).toOption
def text (j : Json) (k : String) : Option String := (get j k).bind (·.getStr?.toOption)
def yes (j : Json) (k : String) (d : Bool) : Bool := ((get j k).bind (·.getBool?.toOption)).getD d
def list (j : Json) (k : String) : List Json := ((get j k).bind (·.getArr?.toOption)).map (·.toList) |>.getD []

def eventOf (j : Json) : Event :=
  { who := (text j "by").getD "", effect := text j "do", target := text j "target", result := text j "result", text := text j "text", allowed := yes j "allowed" true, part := yes j "part" false }

def patternOf (j : Json) : Pattern :=
  { who := text j "by", effect := text j "effect", target := text j "target", result := text j "result", text := text j "text", strange := (keys j).any (!["by", "effect", "target", "result", "text"].contains ·) }

def wordOf (j : Json) : Then :=
  match keys j with
  | ["say"] => .say
  | ["decide"] => .decide <| match text j "decide" with
    | some "allow" => some .allow
    | some "ask" => some .ask
    | some "deny" => some .deny
    | _ => if ((get j "decide").bind (text · "program")) = some "p" then some .ask else none
  | [w] => if ["set", "replace", "perform"].contains w then .other else .strange
  | _ => .strange

def itemOf (j : Json) : Item :=
  let when_ := (get j "when").getD (.mkObj [])
  { after := (get when_ "after").map patternOf, just := (get when_ "just").map patternOf, events := (get when_ "events").bind (·.getNat?.toOption), program := text when_ "program"
    strange := (keys when_).any (!["after", "just", "events", "program"].contains ·), on := (get j "on").map patternOf, does := wordOf ((get j "then").getD .null) }

def Decision.name : Decision → String | .allow => "allow" | .ask => "ask" | .deny => "deny"

def answer (case : Json) : Json :=
  let items := (list case "items").map itemOf
  let past := ((list case "history").map eventOf).reverse
  let now := (get case "event").map eventOf
  let at' (i : Item) := if i.on.isSome then now else none
  let (on, before) := items.partition (·.on.isSome)
  .mkObj [("applies", .arr (items.map fun i => ((applies reader programs i past (at' i)).map Json.bool).getD .null).toArray),
    ("decide", .str (decision reader programs on past now).name), ("go on", .str (decision reader programs before past none).name)]

end Follow

open Lean in
def main (args : List String) : IO UInt32 := do
  match Json.parse (← IO.FS.readFile args.head!) with
  | .ok cases => IO.println (Json.arr ((Follow.list cases "cases").map Follow.answer).toArray).compress; return 0
  | .error why => IO.eprintln why; return 1

#print axioms Follow.the_next_state
#print axioms Follow.the_state_is_enough
#print axioms Follow.one_refusal_is_enough
#print axioms Follow.another_item_never_loosens
#print axioms Follow.order_is_no_matter
#print axioms Follow.a_strange_word_never_loosens
