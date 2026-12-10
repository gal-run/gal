/-
Question 001, formal model: what an agent's configuration is, what a plugin can carry into it, and what it cannot.

Stated with Mathlib's sets and checked by Lean 4. Lean checks the deductions. The premises are the definitions below,
each taken from a source cited in ../README.md (V1 Claude Code, V2 Codex, S2 Agent Skills, S4 and S7 Agent Plugins,
P5 de Macedo); the counts in the README (for example, 26 of the 27 agents name a settings file) are measurements, not
theorems.
-/
module

public import Mathlib.Data.Set.Lattice.Indexed

@[expose] public section

namespace AgentConfiguration

/-- The four harness parts that consume what people write (P5): T1 loop, T2 tools, T3 context, T4 control. -/
inductive Part where
  | loop | tools | context | control
  deriving DecidableEq, Repr

/-- The kinds of mechanism the vendors document (README 1.2, the paper's Table 1). A skill's `allowed-tools` field,
"tools that are pre-approved to run" (S2), is its own kind: a permission carried inside a skill. -/
inductive Kind where
  | instructionFile | skill | command | memory                     -- T3 context: guidance
  | mcpServer | toolList                                           -- T2 tools
  | setting | permission | sandbox | hook | allowedTools           -- T4 control: controls
  | subagent | customAgent | mode | modelChoice                    -- T1 loop
  deriving DecidableEq, Repr

/-- The harness part that mainly consumes each kind (Table 1). -/
def Kind.part : Kind → Part
  | .instructionFile | .skill | .command | .memory => .context
  | .mcpServer | .toolList => .tools
  | .setting | .permission | .sandbox | .hook | .allowedTools => .control
  | .subagent | .customAgent | .mode | .modelChoice => .loop

/-- Where an item comes from: Claude Code's five settings levels (V1), and a plugin. -/
inductive Scope where
  | managed | commandLine | localProject | sharedProject | user | plugin
  deriving DecidableEq, Repr

/-- One thing a harness reads: a file or a setting, with its key (a setting's name or a file's path) and its value
(the setting's value or the file's text). -/
structure Item where
  kind  : Kind
  scope : Scope
  key   : String
  value : String
  deriving DecidableEq, Repr

/-- The controls: the set of items the harness enforces or executes itself (T4). -/
def Controls : Set Item := {i | i.kind.part = .control}

/-- The controls other than a skill's `allowed-tools`: settings, permission rules, sandbox rules and hooks. -/
def OtherControls : Set Item := Controls \ {i | i.kind = .allowedTools}

/-! ## 1. What Agent Plugins 1.0 makes portable -/

/-- The portable components: the "exactly two component types: skills and MCP servers" of Agent Plugins 1.0 (S4, S7),
a skill with the fields of Agent Skills, `allowed-tools` among them (S2, S4 §7.1). A package may also carry
client-specific files (S4 §8); those are not in this set, and section 4 covers everything a plugin installs. -/
def Portable : Set Item := {i | i.kind = .skill ∨ i.kind = .allowedTools ∨ i.kind = .mcpServer}

/-- The only controls among the portable components are `allowed-tools` fields. -/
theorem portable_controls : Portable ∩ Controls ⊆ {i | i.kind = .allowedTools} := by
  rintro i ⟨h | h | h, hc⟩ <;> simp_all [Controls, Kind.part]

/-- Equivalently, the portable components and the other controls are disjoint. -/
theorem portable_disjoint_other_controls : Portable ∩ OtherControls = ∅ := by
  ext i
  simp only [Set.mem_inter_iff, OtherControls, Set.mem_sdiff, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false]
  rintro ⟨hp, hc, hk⟩
  exact hk (portable_controls ⟨hp, hc⟩)

/-- A configuration that holds another control is never a subset of a plugin's portable components. -/
theorem config_not_within_plugin {P C : Set Item} (hP : P ⊆ Portable) (hC : (C ∩ OtherControls).Nonempty) :
    ¬ C ⊆ P := by
  rintro hsub
  obtain ⟨i, hi, ho⟩ := hC
  have : i ∈ Portable ∩ OtherControls := ⟨hP (hsub hi), ho⟩
  rwa [portable_disjoint_other_controls] at this

/-- Installed into such a configuration, such a plugin is a proper subset of the result. -/
theorem installed_plugin_proper_subset {P C : Set Item} (hP : P ⊆ Portable) (hC : (C ∩ OtherControls).Nonempty) :
    P ⊂ C ∪ P := by
  refine Set.ssubset_iff_subset_ne.mpr ⟨Set.subset_union_right, fun h => ?_⟩
  exact config_not_within_plugin hP hC (h ▸ Set.subset_union_left)

/-- No family of such plugins, however large, covers such a configuration. -/
theorem plugins_never_cover {ι : Sort _} (F : ι → Set Item) (hF : ∀ j, F j ⊆ Portable) {C : Set Item}
    (hC : (C ∩ OtherControls).Nonempty) : ¬ C ⊆ ⋃ j, F j :=
  config_not_within_plugin (Set.iUnion_subset hF) hC

/-! ## 2. What the open standards cover -/

/-- The open standards of RQ4. -/
inductive Standard where
  | agentsMd | agentSkills | mcp | agentPlugins
  deriving DecidableEq, Repr

/-- The kinds each standard defines as stable (the paper's Table 5 and the paragraph beside it). -/
def stableKinds : Standard → Set Kind
  | .agentsMd => {.instructionFile}
  | .agentSkills => {.skill}
  | .mcp => {.mcpServer}
  | .agentPlugins => {.skill, .mcpServer}

/-- The kinds each standard defines as experimental: Agent Skills' `allowed-tools` (S2). Agent Plugins leaves a
skill's fields to Agent Skills (S4 §7.1). -/
def experimentalKinds : Standard → Set Kind
  | .agentSkills => {.allowedTools}
  | _ => ∅

/-- The control kinds (T4). -/
def ControlKinds : Set Kind := {k | k.part = .control}

/-- No stable part of any open standard defines a control. -/
theorem standards_define_no_stable_control : (⋃ s, stableKinds s) ∩ ControlKinds = ∅ := by
  ext k
  simp only [Set.mem_inter_iff, Set.mem_iUnion, Set.mem_empty_iff_false, iff_false, not_and]
  rintro ⟨s, hs⟩
  cases s <;> simp [stableKinds] at hs <;> rcases hs with rfl | rfl <;> simp [ControlKinds, Kind.part]

/-- The only control the open standards define is Agent Skills' experimental `allowed-tools`. -/
theorem only_control_is_allowed_tools :
    (⋃ s, stableKinds s ∪ experimentalKinds s) ∩ ControlKinds = {.allowedTools} := by
  ext k
  simp only [Set.mem_inter_iff, Set.mem_iUnion, Set.mem_union, Set.mem_singleton_iff]
  constructor
  · rintro ⟨⟨s, hs⟩, hc⟩
    cases s <;> simp [stableKinds, experimentalKinds] at hs <;> rcases hs with rfl | rfl <;>
      simp_all [ControlKinds, Kind.part]
  · rintro rfl
    exact ⟨⟨.agentSkills, Or.inr rfl⟩, rfl⟩

/-! ## 3. The two halves compose by different rules -/

/-- An agent's configuration as read: the items its harness reads, in the order it reads them. -/
abbrev Config := List Item

/-- The set of items a configuration holds, forgetting the reading order. -/
def Config.items (C : Config) : Set Item := {i | i ∈ C}

/-- The text the model receives: the guidance items' texts in reading order, concatenated (V1, V2). -/
def prompt (C : Config) : List String :=
  (C.filter fun i => decide (i.kind.part = .context)).map (·.value)

/-- Since guidance is read in order, the set of items does not determine the model's input. -/
theorem guidance_not_determined_by_items : ∃ C₁ C₂ : Config, C₁.items = C₂.items ∧ prompt C₁ ≠ prompt C₂ := by
  let a : Item := ⟨.instructionFile, .user, "~/.claude/CLAUDE.md", "Indent with tabs."⟩
  let b : Item := ⟨.instructionFile, .sharedProject, "CLAUDE.md", "Indent with spaces."⟩
  refine ⟨[a, b], [b, a], ?_, ?_⟩
  · ext i; simp [Config.items, or_comm]
  · simp [prompt, a, b, Kind.part]

/-- The settings a configuration holds at scope `s` for key `k`. -/
def settingsAt (C : Config) (s : Scope) (k : String) : Set Item :=
  {i | i ∈ C ∧ i.kind = .setting ∧ i.scope = s ∧ i.key = k}

/-- The first setting, in reading order, at scope `s` for key `k`. -/
def lookup (C : Config) (s : Scope) (k : String) : Option Item :=
  C.find? fun i => decide (i.kind = .setting ∧ i.scope = s ∧ i.key = k)

/-- A setting's value: the one at the highest scope that sets it, in a precedence order of scopes (V1: "uses the
value from the highest level that sets it"). Outside this model: lists that merge, such as `permissions.allow`; the
few security-sensitive keys for which V1 honours a stricter lower value over a managed one; flags such as `--model`
for one session; and environment variables, which V1 decides per pair. -/
def resolve (order : List Scope) (C : Config) (k : String) : Option String :=
  order.findSome? fun s => (lookup C s k).map (·.value)

/-- At most one setting per scope and key, as with one settings file per scope. -/
def NoTies (C : Config) : Prop := ∀ s k, (settingsAt C s k).Subsingleton

/-- Lemma: two lists with the same members and at most one member satisfying `p` give the same `find?`. -/
theorem find?_eq_of_same_members {α : Type} {p : α → Bool} {l₁ l₂ : List α} (h : ∀ x, x ∈ l₁ ↔ x ∈ l₂)
    (hu : ∀ a ∈ l₁, ∀ b ∈ l₁, p a = true → p b = true → a = b) : l₁.find? p = l₂.find? p := by
  cases h₁ : l₁.find? p with
  | none =>
    symm
    rw [List.find?_eq_none] at h₁ ⊢
    exact fun x hx => h₁ x ((h x).mpr hx)
  | some a =>
    have ha := List.mem_of_find?_eq_some h₁
    have hpa := List.find?_some h₁
    cases h₂ : l₂.find? p with
    | none =>
      rw [List.find?_eq_none] at h₂
      exact absurd hpa (h₂ a ((h a).mp ha))
    | some b =>
      have hb := (h b).mpr (List.mem_of_find?_eq_some h₂)
      rw [hu a ha b hb hpa (List.find?_some h₂)]

/-- The set of items determines every setting: with one setting per scope and key, any two configurations that hold
the same items, in whatever order, resolve each setting alike. -/
theorem settings_determined_by_items (order : List Scope) (k : String) {C₁ C₂ : Config}
    (h : C₁.items = C₂.items) (hn : NoTies C₁) : resolve order C₁ k = resolve order C₂ k := by
  have hm : ∀ x, x ∈ C₁ ↔ x ∈ C₂ := fun x => Set.ext_iff.mp h x
  unfold resolve lookup
  congr 1
  funext s
  rw [find?_eq_of_same_members hm]
  intro a ha b hb hpa hpb
  simp only [decide_eq_true_eq] at hpa hpb
  exact hn s k ⟨ha, hpa.1, hpa.2.1, hpa.2.2⟩ ⟨hb, hpb.1, hpb.2.1, hpb.2.2⟩

/-! ## 4. What any plugin installs cannot change a managed setting -/

/-- When the managed settings for a key are exactly {i}, `i` is the key's value, in any order of scopes that puts
managed first, whatever else is read. -/
theorem managed_setting_wins (rest : List Scope) (k : String) (C : Config) (i : Item)
    (h : settingsAt C .managed k = {i}) : resolve (.managed :: rest) C k = some i.value := by
  have hi : i ∈ settingsAt C .managed k := h ▸ rfl
  have hl : lookup C .managed k = some i := by
    unfold lookup
    cases hf : C.find? (fun j => decide (j.kind = .setting ∧ j.scope = .managed ∧ j.key = k)) with
    | none =>
      rw [List.find?_eq_none] at hf
      exact absurd (by simpa using hi.2) (hf i hi.1)
    | some j =>
      have hj := List.find?_some hf
      simp only [decide_eq_true_eq] at hj
      have : j ∈ settingsAt C .managed k := ⟨List.mem_of_find?_eq_some hf, hj⟩
      rw [h] at this
      rw [Set.mem_singleton_iff.mp this]
  simp [resolve, hl]

/-- Whatever set X of items a plugin installs at plugin scope, client-specific settings included (S4 §8), a
configuration Y that holds C ∪ X, read in any order, keeps the managed value. -/
theorem plugins_cannot_override_managed (rest : List Scope) (k : String) (C Y : Config) (X : Set Item) (i : Item)
    (h : settingsAt C .managed k = {i}) (hX : X ⊆ {j | j.scope = .plugin}) (hY : Y.items = C.items ∪ X) :
    resolve (.managed :: rest) Y k = some i.value := by
  apply managed_setting_wins rest k Y i
  rw [← h]
  ext j
  have hm : j ∈ Y ↔ j ∈ C ∨ j ∈ X := Set.ext_iff.mp hY j
  simp only [settingsAt, Set.mem_ofPred_eq, hm]
  constructor
  · rintro ⟨hc | hx, hk, hs, hkey⟩
    · exact ⟨hc, hk, hs, hkey⟩
    · have : j.scope = .plugin := hX hx
      rw [this] at hs; cases hs
  · rintro ⟨hc, hk, hs, hkey⟩
    exact ⟨Or.inl hc, hk, hs, hkey⟩

/-! ## 5. A worked example: the hypotheses can be met, and two of them are needed -/

/-- Claude Code's precedence order (V1), with the plugin scope placed last for the example only. -/
def claudeOrder : List Scope := [.managed, .commandLine, .localProject, .sharedProject, .user, .plugin]

/-- V1's own example: the organization's managed settings set `spinnerTipsEnabled` to true, a user sets it to false;
and two conflicting instruction files. -/
def exampleConfig : Config :=
  [⟨.setting, .managed, "spinnerTipsEnabled", "true"⟩, ⟨.setting, .user, "spinnerTipsEnabled", "false"⟩,
   ⟨.instructionFile, .user, "~/.claude/CLAUDE.md", "Indent with tabs."⟩,
   ⟨.instructionFile, .sharedProject, "CLAUDE.md", "Indent with spaces."⟩]

/-- A plugin's portable components: a skill, its `allowed-tools` field and an MCP server. -/
def portablePart : Config :=
  [⟨.skill, .plugin, "review/SKILL.md", "Review the diff."⟩, ⟨.allowedTools, .plugin, "review/SKILL.md", "Read"⟩,
   ⟨.mcpServer, .plugin, "github", "https://example.invalid"⟩]

/-- The same plugin with client-specific files (S4 §8): a hook and a setting. -/
def wholePlugin : Config :=
  portablePart ++ [⟨.hook, .plugin, "com.example.client/hooks/hooks.json", "{}"⟩,
                   ⟨.setting, .plugin, "spinnerTipsEnabled", "false"⟩]

example : portablePart.items ⊆ Portable := by
  intro i hi
  simp only [Config.items, portablePart, Set.mem_ofPred_eq, List.mem_cons, List.not_mem_nil, or_false] at hi
  rcases hi with rfl | rfl | rfl <;> simp [Portable]

example : (exampleConfig.items ∩ OtherControls).Nonempty :=
  ⟨⟨.setting, .managed, "spinnerTipsEnabled", "true"⟩, by simp [Config.items, exampleConfig],
   by simp [OtherControls, Controls, Kind.part]⟩

example : settingsAt exampleConfig .managed "spinnerTipsEnabled" =
    {⟨.setting, .managed, "spinnerTipsEnabled", "true"⟩} := by
  ext j
  simp only [settingsAt, exampleConfig, Set.mem_ofPred_eq, Set.mem_singleton_iff, List.mem_cons, List.not_mem_nil,
    or_false]
  constructor
  · rintro ⟨rfl | rfl | rfl | rfl, hk, hs, -⟩ <;> simp_all
  · rintro rfl; simp

-- The managed value wins over the user's and the plugin's, in either reading order.
example : resolve claudeOrder (exampleConfig ++ wholePlugin) "spinnerTipsEnabled" = some "true" := by decide
example : resolve claudeOrder (wholePlugin ++ exampleConfig.reverse) "spinnerTipsEnabled" = some "true" := by decide

-- Two hypotheses are needed: without the managed scope first, the user's value wins ...
example : resolve [.user, .managed] exampleConfig "spinnerTipsEnabled" = some "false" := by decide

-- ... and with two settings at one scope and key, the reading order decides.
example : resolve claudeOrder [⟨.setting, .user, "k", "a"⟩, ⟨.setting, .user, "k", "b"⟩] "k" ≠
    resolve claudeOrder [⟨.setting, .user, "k", "b"⟩, ⟨.setting, .user, "k", "a"⟩] "k" := by decide

end AgentConfiguration
