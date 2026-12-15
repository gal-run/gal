/- Configuration studies 009 and 012. A file identity is distinct from its site name.
   A query can combine a profile and a working directory. Output retains order. -/
namespace Configuration
variable {Site Query Output Edit : Type}

abbrev Layout (S : Type) := S → Prop

def Below (A B : Layout Site) : Prop := ∀ s, A s → B s

structure Observer (S Q O : Type) where
  read : Layout S → Q → O
  visible : O → S → Prop
  present : ∀ X q s, visible (read X q) s → X s
  stable : ∀ X Y q, Below Y X → Below (visible (read X q)) Y → read X q = read Y q

/-- An edit retains some original identities and may introduce others on either side. -/
structure Change (S : Type) where
  keep : Layout S
  add : S → Bool

def after (e : Change Site) (X : Layout Site) : Layout Site :=
  fun s => (X s ∧ e.keep s) ∨ e.add s

variable (r : Observer Site Query Output) (edits : Edit → Change Site)
variable (X Y : Layout Site)

/-- Every marker that can be required from the original files under some edit and query. -/
def need : Layout Site := fun s =>
  ∃ i q, r.visible (r.read (after (edits i) X) q) s ∧ ¬ (edits i).add s

def preserves : Prop :=
  ∀ i q, r.read (after (edits i) X) q = r.read (after (edits i) Y) q

theorem need_original : Below (need r edits X) X := by
  intro s h
  obtain ⟨i, q, seen, old⟩ := h
  exact ((r.present _ q s seen).resolve_right old).1

theorem support_criterion (small : Below Y X) :
    preserves r edits X Y ↔ Below (need r edits X) Y := by
  constructor
  · intro equal s membership
    obtain ⟨i, q, seen, old⟩ := membership
    rw [equal i q] at seen
    exact ((r.present _ q s seen).resolve_right old).1
  · intro haveAll i q
    apply r.stable
    · intro s h
      rcases h with ⟨inY, keep⟩ | add
      · exact Or.inl ⟨small s inY, keep⟩
      · exact Or.inr add
    · intro s seen
      by_cases add : (edits i).add s
      · exact Or.inr add
      · have original := (r.present _ q s seen).resolve_right add
        exact Or.inl ⟨haveAll s ⟨i, q, seen, add⟩, original.2⟩

theorem least_solution :
    preserves r edits X (need r edits X) ∧
    ∀ Z, Below Z X → preserves r edits X Z → Below (need r edits X) Z := by
  constructor
  · exact (support_criterion r edits X _ (need_original r edits X)).mpr (fun _ x => x)
  · intro Z sub ok
    exact (support_criterion r edits X Z sub).mp ok

/-- If retaining a selected file under contraction keeps it visible, additions cannot
    create a new need for an originally present identity. -/
def hereditary : Prop :=
  ∀ A B q s, Below A B → A s → r.visible (r.read B q) s → r.visible (r.read A q) s

def enlarge (A B : Layout Site) : Layout Site := fun s => A s ∨ B s

theorem additions (law : hereditary r) (small : Below Y X)
    (today : ∀ q, r.read X q = r.read Y q) (extra : Layout Site) :
    ∀ q, r.read (enlarge X extra) q = r.read (enlarge Y extra) q := by
  intro q
  apply r.stable
  · intro s h
    exact Or.imp (small s) id h
  · intro s seen
    rcases r.present _ q s seen with inX | added
    · have now := law X (enlarge X extra) q s (fun _ h => Or.inl h) inX seen
      rw [today q] at now
      exact Or.inl (r.present _ q s now)
    · exact Or.inr added

/-- Any representation followed by a common decoder must separate distinguishable inputs. -/
theorem information_limit {Input Code : Type} (source : Input → Output)
    (encode : Input → Code) (decode : Code → Output)
    (exactRead : ∀ x, decode (encode x) = source x) (a b : Input) (diff : source a ≠ source b) :
    encode a ≠ encode b := by
  intro collision
  apply diff
  rw [← exactRead a, ← exactRead b, collision]

/-- On a represented range, a selection of representatives suffices for the converse. -/
theorem decodable {Input Code : Type} (source : Input → Output) (encode : Input → Code)
    (representative : Code → Input)
    (sectionLaw : ∀ a, encode (representative (encode a)) = encode a) :
    (∃ decode : Code → Output, ∀ a, decode (encode a) = source a) ↔
    ∀ a b, encode a = encode b → source a = source b := by
  constructor
  · rintro ⟨decode, h⟩ a b eq
    rw [← h a, ← h b, eq]
  · intro constant
    exact ⟨fun code => source (representative code), fun a =>
      constant _ _ (sectionLaw a)⟩

/-- A target with one distinct original label per slot cannot merge two visible labels. -/
theorem distinct_slots {Label Slot : Type} (required : Label → Prop)
    (assign : Label → Slot) (recover : Slot → Label)
    (faithful : ∀ x, required x → recover (assign x) = x)
    (a b : Label) (ha : required a) (hb : required b) (different : a ≠ b) :
    assign a ≠ assign b := by
  intro h
  exact different ((faithful a ha).symm.trans ((congrArg recover h).trans (faithful b hb)))

#print axioms need_original
#print axioms support_criterion
#print axioms least_solution
#print axioms additions
#print axioms information_limit
#print axioms decodable
#print axioms distinct_slots
end Configuration
