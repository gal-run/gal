# Codebook: the sense of an umbrella phrase in an arXiv abstract (measurement M2, question 001)

Each row is one use of one candidate phrase ("agent configuration", "harness configuration", "agent customization",
"agent extensions", "agent setup", "AI configuration", or an inflection) in one arXiv entry. The coder sees the
entry's title and a window of about 170 characters on each side of the first use of the phrase (keyword in context).
Decide what the phrase refers to **in that window**. Use the title only to break a tie.

## Sense (one letter)

- **C, configuration layer.** The phrase refers to what is written or set to shape an LLM-based agent, as an object:
  instructions or system prompts, instruction or context files (AGENTS.md, CLAUDE.md, rules), skills, tool or MCP
  server declarations, permissions, hooks, settings, agent or subagent definitions, workflows. It does not matter
  who writes them (a person, an organization, or an optimizer) or whether the paper studies, generates, attacks or
  governs them.
- **S, setup or experimental condition.** The phrase refers to a combination of model, harness, framework, scaffold,
  hyperparameters, compute or environment used as an experimental arm, a benchmark setting or a deployment setup.
  Typical: "18 model-harness configurations", "agent setup" as the name of a methods section, "we evaluate nine
  configurations".
- **M, multi-agent structure.** The number, roles, topology, team composition or arrangement of agents in a
  multi-agent system, LLM-based or not.
- **O, other.** Any other sense: reinforcement-learning agents, robots and physical configuration spaces, networking,
  economics and simulation, browser or software extensions unrelated to agents, or a meaning that cannot be told.

If the window names configured elements, decide by what they are: instructions, prompts, tools, skills, permissions,
hooks, settings or agent definitions mean **C**; model choice, harness choice, hyperparameters or environment mean
**S**; agent count, roles or topology mean **M**.

## Coding-agent context (y or n)

**y** if the entry is about AI coding agents or AI coding tools (for example Claude Code, Codex, GitHub Copilot,
Cursor, SWE-agent, coding assistants, agentic software engineering), otherwise **n**.

## Output

One line per row, tab-separated, in the input order: `row<TAB>sense<TAB>coding`. Example:
`agent_config-2605.10039v1	C	y`
