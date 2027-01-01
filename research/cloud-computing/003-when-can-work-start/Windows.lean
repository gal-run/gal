import Std

set_option autoImplicit false

namespace Windows

abbrev Row := Nat → Nat

def total : Nat → Row → Nat
  | 0, _ => 0
  | k+1, f => total k f + f k

theorem add (n : Nat) (f g : Row) :
    total n (fun j => f j + g j) = total n f + total n g := by
  induction n with
  | zero => simp [total]
  | succ n ih => simp only [total, ih]; omega

theorem constant (n c : Nat) : total n (fun _ => c) = c * n := by
  induction n with
  | zero => simp [total]
  | succ n ih => simp [total, ih, Nat.mul_succ]

theorem mono (n : Nat) (f g : Row) (h : ∀ j, j < n → f j ≤ g j) :
    total n f ≤ total n g := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    simp only [total]
    exact Nat.add_le_add (ih (fun j hj => h j (by omega))) (h n (by omega))

theorem shift (n : Nat) (f : Row) :
    total n (fun j => f (j+1)) + f 0 = total n f + f n := by
  induction n with
  | zero => simp [total]
  | succ n ih => simp only [total]; omega

theorem ramp (k a : Nat) (pos : 0 < k) :
    total k (fun j => (a+j)/k) = a := by
  induction a with
  | zero =>
    have eq : total k (fun j => j/k) ≤ total k (fun _ => 0) :=
      mono _ _ _ (fun _ h => Nat.le_of_eq (Nat.div_eq_of_lt h))
    simp only [constant, Nat.zero_mul] at eq
    simp only [Nat.zero_add]
    omega
  | succ a ih =>
    have s := shift k (fun j => (a+j)/k)
    simp only [Nat.add_zero, Nat.add_div_right a pos, ih] at s
    have e : (fun j => (a+1+j)/k) = (fun j => (a+(j+1))/k) := by
      funext j; rw [show a+1+j = a+(j+1) by omega]
    rw [e]
    omega

def spread (k a b : Nat) : Row := fun j => (a+b+j)/k - (a+j)/k

theorem spreadCap (k a b c : Nat) (h : b ≤ c*k) (j : Nat) (hj : j < k) :
    spread k a b j ≤ c := by
  have h1 : (a+b+j)/k ≤ (a+j+c*k)/k := Nat.div_le_div_right (by omega)
  rw [Nat.add_mul_div_right _ _ (by omega)] at h1
  unfold spread
  omega

theorem spreadMass (k a b c : Nat) (h : b ≤ c*k) : total k (spread k a b) = b := by
  by_cases pos : 0 < k
  · have e : (fun j => spread k a b j + (a+j)/k) = (fun j => (a+b+j)/k) := by
      funext j
      exact Nat.sub_add_cancel (Nat.div_le_div_right (by omega))
    have eq := congrArg (total k) e
    rw [add k (spread k a b) (fun j => (a+j)/k), ramp _ _ pos, ramp _ _ pos] at eq
    omega
  · have z : k = 0 := by omega
    subst k
    simp [total] at h ⊢
    omega

structure Source where
  cap : Nat
  lo : Nat
  hi : Nat

def Valid (n : Nat) (rs : List Source) :=
  ∀ r ∈ rs, r.lo ≤ r.hi ∧ r.hi ≤ r.cap*n

def supply (k : Nat) : List Source → Nat
  | [] => 0
  | r::rs => supply k rs + min r.hi (r.cap*k)

/-- k distinguished columns and s other columns. The result records only the
    loads in the distinguished columns, but both blocks must actually exist. -/
inductive Real (k s : Nat) : List Source → Row → Prop
  | nil (f : Row) (zero : ∀ j, j < k → f j = 0) : Real k s [] f
  | cons (r : Source) (rs : List Source) (load f g : Row)
      (rest : Real k s rs load)
      (left : ∀ j, j < k → f j ≤ r.cap)
      (right : ∀ j, j < s → g j ≤ r.cap)
      (low : r.lo ≤ total k f + total s g)
      (high : total k f + total s g ≤ r.hi) :
      Real k s (r::rs) (fun j => load j + f j)

theorem necessary {k s : Nat} {rs : List Source} {load : Row}
    (ok : Real k s rs load) : total k load ≤ supply k rs := by
  induction ok with
  | nil f zero =>
    have eq := mono k f (fun _ => 0) (fun j hj => Nat.le_of_eq (zero j hj))
    simpa [constant, supply] using eq
  | cons r rs load f g rest left right low high ih =>
    have lim := mono k f (fun _ => r.cap) left
    rw [constant] at lim
    rw [add, supply]
    omega

theorem construct (k s : Nat) (rs : List Source) (valid : Valid (k+s) rs) :
    Real k s rs (fun j => (supply k rs+j)/k) := by
  induction rs with
  | nil =>
    have eq : (fun j => (supply k []+j)/k) = (fun j => j/k) := by simp [supply]
    rw [eq]
    exact Real.nil _ (fun _ hj => Nat.div_eq_of_lt hj)
  | cons r rs ih =>
    obtain ⟨low, high⟩ := valid r (by simp)
    have prev := ih (fun i hi => valid i (List.mem_cons_of_mem r hi))
    let b := min r.hi (r.cap*k)
    have hb : b ≤ r.cap*k := by unfold b; omega
    have hc : r.hi-b ≤ r.cap*s := by
      rw [Nat.mul_add] at high
      unfold b
      omega
    have mass : total k (spread k (supply k rs) b) + total s (spread s 0 (r.hi-b)) = r.hi := by
      rw [spreadMass _ _ _ _ hb, spreadMass _ _ _ _ hc]
      unfold b
      omega
    have eq : (fun j => (supply k (r::rs)+j)/k) =
        (fun j => (supply k rs+j)/k + spread k (supply k rs) b j) := by
      funext j
      have h : (supply k rs+j)/k ≤ (supply k rs+b+j)/k :=
        Nat.div_le_div_right (by omega)
      unfold spread
      rw [supply]
      change (supply k rs+b+j)/k = _
      omega
    rw [eq]
    exact Real.cons r rs _ _ _ prev (spreadCap _ (supply k rs) _ _ hb) (spreadCap _ 0 _ _ hc)
      (by omega) (by omega)

theorem threshold (k s q : Nat) (rs : List Source) (valid : Valid (k+s) rs) :
    (∃ load, Real k s rs load ∧ ∀ j, j < k → q ≤ load j) ↔ q*k ≤ supply k rs := by
  constructor
  · rintro ⟨load, ok, hits⟩
    have h := mono k (fun _ => q) load hits
    rw [constant] at h
    exact Nat.le_trans h (necessary ok)
  · intro h
    refine ⟨_, construct k s rs valid, ?_⟩
    intro j hj
    apply (Nat.le_div_iff_mul_le (by omega)).2
    omega

theorem complement (c q x : Nat) (live : x ≤ c) (h : q ≤ c) :
    x < q ↔ c-q+1 ≤ c-x := by omega

theorem dualMass (c n l u : Nat) (f : Row) (ok : ∀ j, j < n → f j ≤ c)
    (bounds : l ≤ u ∧ u ≤ c*n) :
    (l ≤ total n f ∧ total n f ≤ u) ↔
    (c*n-u ≤ total n (fun j => c-f j) ∧ total n (fun j => c-f j) ≤ c*n-l) := by
  have eq : total n f + total n (fun j => c-f j) = c*n := by
    rw [← add, ← constant]
    apply Nat.le_antisymm
    · apply mono; intro j hj; have := ok j hj; omega
    · apply mono; intro j hj; omega
  omega

theorem pooled (k : Nat) (rs : List Source) :
    supply k rs ≤ min ((rs.map Source.hi).sum) ((rs.map Source.cap).sum*k) := by
  induction rs with
  | nil => simp [supply]
  | cons r rs ih =>
    simp only [supply, List.map_cons, List.sum_cons, Nat.add_mul]
    omega

def best (rs : List Source) (q : Nat) : Nat → Nat
  | 0 => 0
  | m+1 => if q*(m+1) ≤ supply (m+1) rs then m+1 else best rs q m

theorem maximum (rs : List Source) (q m : Nat) :
    best rs q m ≤ m ∧ q * best rs q m ≤ supply (best rs q m) rs ∧
    ∀ k, k ≤ m → q*k ≤ supply k rs → k ≤ best rs q m := by
  induction m with
  | zero => simp [best]
  | succ m ih =>
    rw [best]
    split
    · exact ⟨by omega, by assumption, fun _ h _ => h⟩
    · refine ⟨by omega, ih.2.1, ?_⟩
      intro k hk hit
      by_cases e : k = m+1
      · subst k; contradiction
      · exact ih.2.2 _ (by omega) hit

#print axioms maximum
#print axioms threshold
#print axioms construct
#print axioms necessary
#print axioms complement
#print axioms dualMass
#print axioms pooled
end Windows
