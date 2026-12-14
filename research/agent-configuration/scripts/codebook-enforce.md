# Codebook: what "enforce" means where agents are studied (M9, question E001)

The unit is one use of the word: the first form of "enforce" (enforce, enforced, enforcing, enforcement, enforceable)
in the title and abstract of one arXiv entry, read in a window of about 170 characters on each side. The question for
every row is the same:

> Who or what, in this sentence, makes the rule or property hold, and how?

Code the sense the sentence states, from the window alone. Do not infer a mechanism the window does not name.

## Codes

| Code | Sense | The window says that |
|---|---|---|
| `D` | delivered | a rule, policy or configuration is distributed or installed intact (signed, versioned, propagated). |
| `L` | loaded | a rule is made to be read or applied by the system: put in the context, consulted by the harness, given precedence. |
| `F` | followed | the model is made to comply from the inside: by an instruction or prompt, by fine-tuning, by a reward in training, by in-context examples. The result holds with some probability. |
| `E` | enforced | a mechanism outside the model makes the behaviour satisfy the rule: it blocks, filters, rejects, edits or constrains actions or outputs before they take effect (a runtime monitor, a guard that blocks, a sandbox, access control, constrained decoding, a verifier that gates an action, a type system, a shield). |
| `X` | detected | breaches are found afterwards: auditing, logging for review, evaluating whether agents complied. |
| `P` | upheld by people | law, regulation, contracts, standards bodies, an organization's governance, human oversight. |
| `U` | unspecified | a rule or policy is said to be enforced on an agent, but the window does not say by what (no mechanism, no training, no person named). |
| `O` | other | the word is not about a rule for an agent's behaviour: a property of a method or a model (enforce sparsity, consistency in a loss, a constraint in optimization), or rules among parts of a system that are not about what an agent may do. |

Rules:

- A window that names both a training method and a runtime mechanism is coded by what the word "enforce" is attached
  to in the sentence.
- "Enforce" in a sentence about making agents follow a policy by a learned guard model that blocks outputs is `E`
  (the guard is outside the agent's model and acts before the effect), even though the guard itself is statistical.
- A proposed method described only as "enforcing safety" with no mechanism in the window is `U`.

## Fields

Coder B answers one line per row, `row<TAB>code`. Coder A's file adds a **note** where the choice was close:
`row<TAB>code<TAB>note`.

## Process

1. Coder A codes every row.
2. Coder B codes every row from the same windows, blind to coder A. Agreement is Cohen's kappa on the eight codes.
3. Disagreements are settled by reading the whole abstract; the settled code and the reason go into the coded file.
