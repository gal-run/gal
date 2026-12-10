/-
Question 001, formal model: what an agent's configuration is, and why a plugin is never all of it.

Checked by Lean 4 alone (no Mathlib). Lean checks the deductions. The premises are definitions taken from the
sources cited in ../README.md (V1 Claude Code, V2 Codex, S2 Agent Skills, S4/S7 Agent Plugins, P5 de Macedo); the
counts in the README (for example, 26 of the 27 agents name a settings file) are measurements, not theorems.
-/

namespace AgentConfiguration

/-- The four harness parts that consume what people write (P5): T1 loop, T2 tools, T3 context, T4 control. -/
inductive Part where
  | loop | tools | context | control
  deriving DecidableEq, Repr

/-- The kinds of mechanism the vendors document (README 1.2, the paper's Table 1). -/
inductive Kind where
  | instructionFile | skill | command | memory            -- T3 context: guidance
  | mcpServer | toolList                                  -- T2 tools
  | setting | permission | sandbox | hook                 -- T4 control: controls
  | subagent | customAgent | mode | modelChoice           -- T1 loop
  deriving DecidableEq, Repr

/-- The harness part that consumes each kind (Table 1). -/
def Kind.part : Kind → Part
  | .instructionFile | .skill | .command | .memory => .context
  | .mcpServer | .toolList => .tools
  | .setting | .permission | .sandbox | .hook => .control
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

/-- An agent's configuration: the items its harness reads, in the order it reads them. As a set, its members. -/
abbrev Config := List Item

/-- The controls half: items the harness enforces or executes itself (T4). -/
def Item.isControl (i : Item) : Prop := i.kind.part = .control

/-! ## 1. A plugin is never the whole configuration -/

/-- Agent Plugins 1.0 defines "exactly two component types: skills and MCP servers" (S7). -/
def AgentPlugin (P : Config) : Prop := ∀ i ∈ P, i.kind = .skill ∨ i.kind = .mcpServer

/-- An Agent Plugins 1.0 package contains no control. -/
theorem plugin_has_no_control {P : Config} (hP : AgentPlugin P) : ∀ i ∈ P, ¬ i.isControl := by
  intro i hi hc
  rcases hP i hi with h | h <;> simp [Item.isControl, h, Kind.part] at hc

/-- A configuration that holds a control is never contained in a plugin. -/
theorem config_not_within_plugin {P C : Config} (hP : AgentPlugin P) (hC : ∃ i ∈ C, i.isControl) : ¬ C ⊆ P := by
  intro hsub
  obtain ⟨i, hi, hc⟩ := hC
  exact plugin_has_no_control hP i (hsub hi) hc

/-- Installing a plugin into a configuration that holds a control makes it a proper subset of the result. -/
theorem installed_plugin_proper_subset {P C : Config} (hP : AgentPlugin P) (hC : ∃ i ∈ C, i.isControl) :
    P ⊆ C ++ P ∧ ¬ (C ++ P) ⊆ P := by
  refine ⟨List.subset_append_right C P, config_not_within_plugin hP ?_⟩
  obtain ⟨i, hi, hc⟩ := hC
  exact ⟨i, List.mem_append_left P hi, hc⟩

/-- No family of plugins, however large, covers a configuration that holds a control. -/
theorem plugins_never_cover {ι : Type} (F : ι → Config) (hF : ∀ j, AgentPlugin (F j)) {C : Config}
    (hC : ∃ i ∈ C, i.isControl) : ¬ ∀ i ∈ C, ∃ j, i ∈ F j := by
  intro hcov
  obtain ⟨i, hi, hc⟩ := hC
  obtain ⟨j, hj⟩ := hcov i hi
  exact plugin_has_no_control (hF j) i hj hc

/-! ## 2. What the open standards cover -/

/-- The open standards of RQ4. -/
inductive Standard where
  | agentsMd | agentSkills | mcp | agentPlugins
  deriving DecidableEq, Repr

inductive Status where
  | stable | experimental
  deriving DecidableEq, Repr

/-- The kinds each standard defines (the paper's Table 5). Agent Skills' `allowed-tools` field lists tools
"pre-approved to run" and is "Experimental" (S2): a permission, experimentally. -/
def covers : Standard → Kind → Option Status
  | .agentsMd, .instructionFile => some .stable
  | .agentSkills, .skill => some .stable
  | .agentSkills, .permission => some .experimental
  | .mcp, .mcpServer => some .stable
  | .agentPlugins, .skill => some .stable
  | .agentPlugins, .mcpServer => some .stable
  | _, _ => none

/-- No stable part of any open standard defines a control. -/
theorem standards_define_no_stable_control (s : Standard) (k : Kind) (h : covers s k = some .stable) :
    k.part ≠ .control := by
  cases s <;> cases k <;> simp [covers, Kind.part] at h ⊢

/-- The only control any open standard defines is Agent Skills' experimental `allowed-tools`. -/
theorem only_control_is_allowed_tools (s : Standard) (k : Kind) (st : Status) (h : covers s k = some st)
    (hc : k.part = .control) : s = .agentSkills ∧ k = .permission ∧ st = .experimental := by
  cases s <;> cases k <;> simp [covers, Kind.part] at h hc ⊢ <;> exact h.symm

/-! ## 3. The two halves compose by different rules -/

/-- The text the model receives: the guidance items' texts in reading order, to be concatenated (V1, V2). -/
def prompt (C : Config) : List String :=
  (C.filter fun i => decide (i.kind.part = .context)).map (·.value)

/-- Guidance depends on order: the same set of files, read in another order, gives the model another input. -/
theorem guidance_depends_on_order : ∃ C₁ C₂ : Config, C₁.Perm C₂ ∧ prompt C₁ ≠ prompt C₂ := by
  let a : Item := ⟨.instructionFile, .user, "~/.claude/CLAUDE.md", "Indent with tabs."⟩
  let b : Item := ⟨.instructionFile, .sharedProject, "CLAUDE.md", "Indent with spaces."⟩
  refine ⟨[a, b], [b, a], List.Perm.swap b a [], ?_⟩
  simp [prompt, a, b, Kind.part]

/-- The first setting, in reading order, at scope `s` for key `k`. -/
def lookup (C : Config) (s : Scope) (k : String) : Option Item :=
  C.find? fun i => decide (i.kind = .setting ∧ i.scope = s ∧ i.key = k)

/-- A setting's value: the one at the highest scope that sets it, in a precedence order of scopes (V1: "uses the
value from the highest level that sets it"). Lists that merge, such as `permissions.allow`, are outside this model. -/
def resolve (order : List Scope) (C : Config) (k : String) : Option String :=
  order.findSome? fun s => (lookup C s k).map (·.value)

/-- At most one setting per scope and key, as with one settings file per scope. -/
def NoTies (C : Config) : Prop :=
  ∀ a ∈ C, ∀ b ∈ C, a.kind = .setting → b.kind = .setting → a.scope = b.scope → a.key = b.key → a = b

theorem find?_perm_of_unique {α : Type} {p : α → Bool} {l₁ l₂ : List α} (h : l₁.Perm l₂)
    (hu : ∀ a ∈ l₁, ∀ b ∈ l₁, p a = true → p b = true → a = b) : l₁.find? p = l₂.find? p := by
  induction h with
  | nil => rfl
  | cons x _ ih =>
    simp only [List.find?_cons]
    cases p x
    · exact ih fun a ha b hb => hu a (List.mem_cons_of_mem _ ha) b (List.mem_cons_of_mem _ hb)
    · rfl
  | swap x y l =>
    simp only [List.find?_cons]
    cases hx : p x <;> cases hy : p y <;> simp
    exact hu y (by simp) x (by simp) hy hx
  | trans h₁ _ ih₁ ih₂ =>
    rw [ih₁ hu, ih₂ fun a ha b hb => hu a (h₁.mem_iff.mpr ha) b (h₁.mem_iff.mpr hb)]

/-- Controls do not depend on order: with one setting per scope and key, any reading order resolves alike. -/
theorem controls_independent_of_order (order : List Scope) (k : String) {C₁ C₂ : Config} (h : C₁.Perm C₂)
    (hn : NoTies C₁) : resolve order C₁ k = resolve order C₂ k := by
  unfold resolve lookup
  congr 1
  funext s
  rw [find?_perm_of_unique h]
  intro a ha b hb hpa hpb
  simp only [decide_eq_true_eq] at hpa hpb
  exact hn a ha b hb hpa.1 hpb.1 (hpa.2.1.trans hpb.2.1.symm) (hpa.2.2.trans hpb.2.2.symm)

/-- A managed setting wins: in any order that puts the managed scope first, whatever else is read. -/
theorem managed_setting_wins (rest : List Scope) (k : String) (C : Config) (i : Item) (hi : i ∈ C)
    (hk : i.kind = .setting) (hs : i.scope = .managed) (hkey : i.key = k)
    (hu : ∀ j ∈ C, j.kind = .setting → j.scope = .managed → j.key = k → j = i) :
    resolve (.managed :: rest) C k = some i.value := by
  have hl : lookup C .managed k = some i := by
    unfold lookup
    cases hf : C.find? (fun i => decide (i.kind = .setting ∧ i.scope = .managed ∧ i.key = k)) with
    | none =>
      rw [List.find?_eq_none] at hf
      exact absurd (by simp [hk, hs, hkey]) (hf i hi)
    | some j =>
      have hj := List.find?_some hf
      have hm := List.mem_of_find?_eq_some hf
      simp only [decide_eq_true_eq] at hj
      rw [hu j hm hj.1 hj.2.1 hj.2.2]
  simp [resolve, hl]

/-- Installing plugins cannot change a managed setting: items at plugin scope never override it, in any order. -/
theorem plugins_cannot_override_managed (rest : List Scope) (k : String) (C X Y : Config) (i : Item) (hi : i ∈ C)
    (hk : i.kind = .setting) (hs : i.scope = .managed) (hkey : i.key = k)
    (hu : ∀ j ∈ C, j.kind = .setting → j.scope = .managed → j.key = k → j = i)
    (hX : ∀ j ∈ X, j.scope = .plugin) (hY : Y.Perm (C ++ X)) :
    resolve (.managed :: rest) Y k = some i.value := by
  apply managed_setting_wins rest k Y i (hY.mem_iff.mpr (List.mem_append_left X hi)) hk hs hkey
  intro j hj hjk hjs hjkey
  rcases List.mem_append.mp (hY.mem_iff.mp hj) with hc | hx
  · exact hu j hc hjk hjs hjkey
  · rw [hX j hx] at hjs; cases hjs

/-! ## 4. The hypotheses can be met: a worked example -/

/-- Claude Code's precedence order (V1), with the plugin scope placed last for the example only. -/
def claudeOrder : List Scope := [.managed, .commandLine, .localProject, .sharedProject, .user, .plugin]

/-- An organization's configuration: a managed model setting, a user's own, and two instruction files. -/
def exampleConfig : Config :=
  [⟨.setting, .managed, "model", "approved-model"⟩, ⟨.setting, .user, "model", "my-model"⟩,
   ⟨.instructionFile, .user, "~/.claude/CLAUDE.md", "Indent with tabs."⟩,
   ⟨.instructionFile, .sharedProject, "CLAUDE.md", "Indent with spaces."⟩]

/-- A plugin with a skill and an MCP server. -/
def examplePlugin : Config :=
  [⟨.skill, .plugin, "review/SKILL.md", "Review the diff."⟩, ⟨.mcpServer, .plugin, "github", "https://example.invalid"⟩]

example : AgentPlugin examplePlugin := by
  intro i hi; simp [examplePlugin] at hi; rcases hi with h | h <;> simp [h]

example : ∃ i ∈ exampleConfig, i.isControl := ⟨_, List.mem_cons_self .., by simp [Item.isControl, Kind.part]⟩

example : resolve claudeOrder (exampleConfig ++ examplePlugin) "model" = some "approved-model" := by decide

example : resolve claudeOrder (examplePlugin ++ exampleConfig.reverse) "model" = some "approved-model" := by decide

end AgentConfiguration
