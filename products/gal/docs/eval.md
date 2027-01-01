# One evaluation, several places to run it

Use `gal eval` for advice when a rule depends on what a change means. The repository owner chooses the question, context and allowed events. The person or runner making the request chooses the service. Review can read the result later. This pilot does not install hooks, replace `gal check`, or change the result of a native check.

## Try a question without an account

Save this as `.agents/evals/setup.toml` in a trusted project that already has both named files. Commit the plan before trying a change to either file.

```toml
version = 1
rule = "setup-undo"
owner = "maintainers"
decide = { judge = "Setup includes a working way to undo each installation step. If the steps are incomplete, report insufficient evidence." }
paths = ["docs/setup.md", "docs/removal.md"]
stages = ["manual", "pre-commit", "ci", "pull-request"]
```

Use `gal eval --plan .agents/evals/setup.toml` from the project root. A preview identifies the rule, owner, paths, policy hash, revision and evidence hash. A skipped result means the event was disabled or no selected file changed. No network request occurs without `--send` and a provider choice.

This uses the [judge sentence](format.md#when-no-pattern-can-say-it) separately from active controls. The example is one advisory evaluation plan. The experimental file is read only when explicitly named. Edit the allowed list to fit your project. An empty list disables the plan. The plan in the trusted base governs the candidate, so a change cannot assign itself a different rule.

## Choose one account

Set the selected profile in your trusted user environment or CI secret store. Keep credentials out of Git, arguments and agent settings. Use a full Chat Completions URL ending in `/chat/completions`. The service must support a system message, a user message, a 512-token output cap, and a single text answer as JSON. A provider using another protocol needs a compatible adapter.

| Choice | Operator settings |
|---|---|
| `--provider own` | `GAL_EVAL_OWN_URL`, `GAL_EVAL_OWN_MODEL`, `GAL_EVAL_OWN_KEY`. No GAL account or connection is required. A local server at `http://127.0.0.1:8080/v1/chat/completions` can work without a key. |
| `--provider hosted` | Use the full HTTPS address, model and dedicated key from the managed service in `GAL_EVAL_HOSTED_URL`, `GAL_EVAL_HOSTED_MODEL`, `GAL_EVAL_HOSTED_KEY`. No direct-provider key is used. |

The endpoint is controlled by your environment. Check the domain and model there before authorizing. HTTPS is required except for a direct loopback address. There is no provider fallback, redirect or automatic resubmission after an uncertain reply. Each new submission can incur charges.

```sh
gal eval --plan .agents/evals/setup.toml --provider own --send
```

To use the hosted account instead, select `--provider hosted`. Only the selected account receives the model name, judging instructions, question, and **full before and after text and paths of the declared files**, including unchanged context. List only material approved for this service. Project owner, revision IDs and unrelated files stay local. Predicted findings may quote submitted text. Treat outputs as sensitive, untrusted data. Never execute them.

## Choose when

Pass `--stage` on each invocation. A stage name selects a view. The owner also chooses the trigger by calling the command from a hook, CI job or scheduler.

| Stage | Source of the plan and the evidence |
|---|---|
| `manual` (default), `agent-finish` | HEAD and saved files. Run on a trusted working directory, before committing. |
| `pre-commit` | HEAD and the index tree. Honors an alternate index selected by Git. |
| `pre-push` | One pair of remote and local commit IDs from the hook per updated branch. |
| `ci`, `pull-request`, `scheduled` | Explicit base and head commit IDs, also for revisiting a historical pair. |

For the last four, give `--base "$base" --head "$head"` using full commit IDs present locally. Use a reviewed baseline. Do not substitute the checkout or an automatic merge commit. For a new branch choose a baseline explicitly. For a deleted ref skip the comparison. A missing commit is an error. Use a new trial name for an intentional fresh sample on a schedule.

Commit an explicit list of one to sixteen regular UTF-8 files. Use simple relative paths. No glob expansion. A deleted file, a symlink or missing context is unresolved. Newly added files may have an empty baseline. The serialized evidence must fit 65,536 bytes. Saved files can change during a read. Changed snapshots the command observes are withheld. Prefer immutable commits in automation.

## Use the result

```sh
gal eval --plan .agents/evals/setup.toml --stage ci --base "$base" --head "$head" \
  --provider own --send > "$result"
gal review --base "$base" --head "$head" < "$result"
```

Use a private result file from a trusted job. GAL Review rechecks the base, head, plan and evidence for findings. It needs no account. Pass current PR IDs again before presenting. The advisory Markdown can go to a terminal or GitHub job summary. A reviewer can also consume a result from pre-push or scheduled work on the same pair. The file is not signed. Never accept a result supplied by a pull request.

| JSON `answer.status` | Meaning |
|---|---|
| `preview`, `skipped` | No assessment. |
| `insufficient` | A fact is missing or the judge needs context. |
| `unavailable` | The service, account or trial could not return a verified answer. |
| `finding` | Read the path, line, reason and suggested repair. |
| `clear` | The evaluator reported no concern. A person retains authority. |

Unavailable submissions and invalid invocations return 2. Other evaluation records return 0, including findings. Look at the record for the assessment. A stale or invalid review returns 2. Keep independent checks running with their original exit status.

## Reuse and repeat

The default trial is named `default`. An account, policy, request, revision or evidence change creates a different submission. Identical committed inputs can be reused across events in one trusted state directory. The JSON reports `reused` and a submission ID. Use `--trial sample-2` for another deliberate measurement. Reading a receipt is free of inference calls.

Local reservations and verified answers live under `$HOME/.local/state/gal/evals`. Set `GAL_EVAL_STATE` to a private absolute directory outside the checkout to choose a different store. Preserve it across jobs to share reservations. A concurrent reader may see unavailable until the first request finishes. A lost response leaves a reservation. Check the provider's usage before making a new trial. Separate runners with independent stores cannot deduplicate each other. Use one submitter for a given job.

[Evidence and limits](../../../research/evaluations/providers.md) · [Native checks](check.md)
