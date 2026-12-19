/-!
# The line between open and secret (study 001)

An item is anything the company could publish: a file, a folder, a dataset, a model, a document. The rule looks only at
properties of the item itself. It never looks at a date, a product, a price, a vendor, a law or a headcount, which is what
lets it hold for years. `classify` has no other argument, so time-invariance is a property of its type.

Open is the default. A secret verdict always names exactly one reason, and that reason is a property the item really has.
-/

/-- The only reasons an item may stay closed. -/
inductive Reason where
  | credential   -- keys, tokens, passwords: replaced if exposed, never published
  | personal     -- personal or health data its subject has not chosen to publish
  | customer     -- customer data and what customers told us in confidence
  | attack       -- infrastructure detail that would help an attacker (addresses, topology, an unfixed weakness)
  | thirdParty   -- material we have no right to redistribute
  | tradeSecret  -- an item on the trade-secret register, with an owner, a reason and a review date
  deriving DecidableEq, Repr

structure Item where
  published : Bool         -- already public: nothing can make it secret again
  credential : Bool
  personal : Bool
  customer : Bool
  attack : Bool
  thirdParty : Bool
  designated : Bool        -- on the trade-secret register
  deriving DecidableEq, Repr

inductive Verdict where
  | isOpen
  | isSecret (r : Reason)
  deriving DecidableEq, Repr

/-- The line. Reasons are checked in a fixed order, so an item with several reasons still gets exactly one verdict. -/
def classify (i : Item) : Verdict :=
  if i.published then .isOpen
  else if i.credential then .isSecret .credential
  else if i.personal then .isSecret .personal
  else if i.customer then .isSecret .customer
  else if i.attack then .isSecret .attack
  else if i.thirdParty then .isSecret .thirdParty
  else if i.designated then .isSecret .tradeSecret
  else .isOpen

/-- The property each reason stands for. -/
def holds (i : Item) : Reason → Bool
  | .credential => i.credential
  | .personal => i.personal
  | .customer => i.customer
  | .attack => i.attack
  | .thirdParty => i.thirdParty
  | .tradeSecret => i.designated

/-- Every secret verdict is justified: the reason it names is a property the item has. -/
theorem secret_is_justified (i : Item) (r : Reason) (h : classify i = .isSecret r) : holds i r = true := by
  unfold classify at h
  cases i with
  | mk p c pe cu a t d =>
    cases p <;> cases c <;> cases pe <;> cases cu <;> cases a <;> cases t <;> cases d <;>
      simp_all <;> (try subst h) <;> rfl

/-- Open by default: an unpublished item with no reason is open. -/
theorem open_by_default (i : Item)
    (h : i.credential = false ∧ i.personal = false ∧ i.customer = false ∧ i.attack = false ∧
      i.thirdParty = false ∧ i.designated = false) : classify i = .isOpen := by
  obtain ⟨h1, h2, h3, h4, h5, h6⟩ := h
  unfold classify; simp [h1, h2, h3, h4, h5, h6]

/-- An item is open exactly when it is published or has no reason. -/
theorem open_iff (i : Item) :
    classify i = .isOpen ↔
      (i.published = true ∨ (i.credential = false ∧ i.personal = false ∧ i.customer = false ∧ i.attack = false ∧
        i.thirdParty = false ∧ i.designated = false)) := by
  cases i with
  | mk p c pe cu a t d =>
    cases p <;> cases c <;> cases pe <;> cases cu <;> cases a <;> cases t <;> cases d <;> simp [classify]

/-- Nothing is a trade secret by default: that verdict needs a designation on the register. -/
theorem trade_secret_needs_designation (i : Item) (h : classify i = .isSecret .tradeSecret) : i.designated = true :=
  secret_is_justified i .tradeSecret h

/-- Publication cannot be undone: once published, an item is open whatever else is true of it. -/
theorem published_stays_open (i : Item) (h : i.published = true) : classify i = .isOpen := by
  unfold classify; simp [h]

/-- Publishing is the only change of `published`, and it only ever sets it. -/
def publish (i : Item) : Item := { i with published := true }

theorem publish_is_final (i : Item) : classify (publish i) = .isOpen :=
  published_stays_open (publish i) rfl
