import Std

set_option autoImplicit false
namespace Rights

def safe (c p q : Nat) (f g : Nat → Nat) :=
  ∀ a b, a ≤ p → b ≤ q → f a + g b ≤ c

theorem simultaneous (c p q i j : Nat) (f g : Nat → Nat)
    (hi : i ≤ p) (hj : j ≤ q)
    (left : ∀ a, a ≤ p → f a ≤ f i) (right : ∀ b, b ≤ q → g b ≤ g j) :
    safe c p q f g ↔ f i + g j ≤ c := by
  constructor
  · exact fun h => h i j hi hj
  · intro h a b ha hb
    exact Nat.le_trans (Nat.add_le_add (left a ha) (right b hb)) h

theorem dominated (f : Nat → Nat) (p i : Nat)
    (real : ∀ a, a ≤ p → f a ≤ a) (top : ∀ a, a ≤ p → f a ≤ f i)
    (a : Nat) (ok : a ≤ p) : f a ≤ min a (f i) :=
  Nat.le_min.mpr ⟨real a ok, top a ok⟩

theorem conserved (c r s a b : Nat) (disjoint : r+s ≤ c) :
    min a r + min b s ≤ c := by omega

theorem overlap (c : Nat) (h : 0 < c) : ¬ safe c c c id id := by
  intro ok
  have bad := ok c c (by omega) (by omega)
  simp only [id] at bad
  omega

def starts (r s a b : Nat) := min a r + min b s
def loss (p q r s : Nat) := max (p-r) (q-s)

theorem concentrated (c : Nat) (f g : Nat → Nat) (h : safe c c c f g)
    (idle : f 0 = 0 ∧ g 0 = 0) :
    f c + g 0 ≤ c/2 ∨ f 0 + g c ≤ c/2 := by
  have full := h c c (by omega) (by omega)
  omega

theorem lower (c p q r s a b : Nat) (split : r+s=c)
    (burst : a+b=c) (x : a ≤ p) (y : b ≤ q) :
    c-loss p q r s ≤ starts r s a b := by
  unfold starts loss
  omega

theorem attained (c p q r s : Nat) (split : r+s=c)
    (left : p ≤ c) (right : q ≤ c) (reach : c ≤ p+q) :
    ∃ a b, a ≤ p ∧ b ≤ q ∧ a+b=c ∧ starts r s a b = c-loss p q r s := by
  by_cases h : p-r ≥ q-s
  · refine ⟨p,c-p,?_⟩
    unfold starts loss
    omega
  · refine ⟨c-q,q,?_⟩
    unfold starts loss
    omega

theorem bestSplit (c r s : Nat) (split : r+s=c) :
    c-loss c c r s = min r s ∧ min r s ≤ c/2 := by unfold loss; omega

theorem balanced (c : Nat) : c-loss c c (c/2) (c-c/2) = c/2 := by
  unfold loss; omega

theorem forty (p r s : Nat) (pk : 20 ≤ p ∧ p ≤ 40) (split : r+s=40) :
    40-loss p p r s ≤ 40-loss p p 20 20 ∧
    (38 ≤ 40-loss p p 20 20 ↔ p ≤ 22) := by unfold loss; omega

#print axioms simultaneous
#print axioms dominated
#print axioms conserved
#print axioms overlap
#print axioms concentrated
#print axioms lower
#print axioms attained
#print axioms bestSplit
#print axioms balanced
#print axioms forty

#eval show IO Unit from do
  for c in List.range 9 do
    for p in List.range (c+1) do
      for q in List.range (c+1) do
        if p+q ≥ c then
          for r in List.range (c+1) do
            IO.println s!"two {c},{p},{q},{r},{c-loss p q r (c-r)}"
  for d in List.range 21 do
    let p := 20+d
    IO.println s!"forty {p},{40-loss p p 20 20}"

end Rights
