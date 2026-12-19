/-!
# What publishing does to a trade secret, and what keeping one requires (study 003)

The four regimes studied share one definition (DTSA 18 U.S.C. § 1839(3); RSMo § 417.453(4); Directive (EU) 2016/943
Art. 2(1); Israel's Commercial Torts Law § 5): information is a trade secret only while
(1) it is not generally known or readily accessible, (2) it has value because it is secret, and
(3) its holder takes reasonable measures to keep it secret. This file models those three conditions and GAL's register.
-/

abbrev Role := Nat

structure Info where
  generallyKnown : Bool
  valueFromSecrecy : Bool
  designated : Bool           -- on GAL's trade-secret register
  released : Bool             -- the register records a decision to publish it
  readers : List Role         -- who can read it
  needToKnow : List Role      -- who the register says must read it
  deriving Repr

/-- The register's measure: everyone who can read the item is on its need-to-know list. -/
def reasonableMeasures (i : Info) : Prop := ∀ r, r ∈ i.readers → r ∈ i.needToKnow

/-- The shared statutory definition. -/
def isTradeSecret (i : Info) : Prop :=
  i.generallyKnown = false ∧ i.valueFromSecrecy = true ∧ reasonableMeasures i

/-- Publishing makes the information generally known. -/
def publish (i : Info) : Info := { i with generallyKnown := true }

theorem publishing_ends_trade_secret (i : Info) : ¬ isTradeSecret (publish i) := by
  intro h
  exact Bool.noConfusion h.1

/-- Nothing GAL can do afterwards makes published information secret again: the operations it has (granting a reader,
releasing, designating) leave `generallyKnown` as it is. -/
inductive Op where
  | grant (r : Role)
  | release
  | designate
  deriving Repr

def apply (i : Info) : Op → Info
  | .grant r => { i with readers := r :: i.readers }
  | .release => { i with released := true }
  | .designate => { i with designated := true }

theorem no_operation_restores_secrecy (i : Info) (ops : List Op) (h : i.generallyKnown = true) :
    (ops.foldl apply i).generallyKnown = true := by
  induction ops generalizing i with
  | nil => simpa using h
  | cons o rest ih => cases o <;> exact ih _ h

/-- The batch review: a designated item that has not been released is left closed; any other item is published. -/
def batchReview (i : Info) : Info := if i.designated ∧ ¬ i.released then i else publish i

theorem review_never_publishes_a_designated_item (i : Info) (hd : i.designated = true) (hr : i.released = false)
    (hk : i.generallyKnown = false) : (batchReview i).generallyKnown = false := by
  simp [batchReview, hd, hr, hk]

theorem review_keeps_a_designated_secret (i : Info) (hd : i.designated = true) (hr : i.released = false)
    (hs : isTradeSecret i) : isTradeSecret (batchReview i) := by
  simp [batchReview, hd, hr]; exact hs

/-- Granting a reader keeps the measures only when that reader is on the need-to-know list. -/
theorem grant_on_list_keeps_measures (i : Info) (r : Role) (hm : reasonableMeasures i) (hr : r ∈ i.needToKnow) :
    reasonableMeasures (apply i (.grant r)) := by
  intro x hx
  simp [apply] at hx
  rcases hx with rfl | hx
  · exact hr
  · exact hm x hx

theorem grant_off_list_breaks_measures (i : Info) (r : Role) (hr : r ∉ i.needToKnow) :
    ¬ reasonableMeasures (apply i (.grant r)) := by
  intro hm
  exact hr (hm r (by simp [apply]))
