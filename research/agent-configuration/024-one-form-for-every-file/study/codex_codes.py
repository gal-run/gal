#!/usr/bin/env python3
"""My classification of every field of Codex, by the rules of PROTOCOL.md and AMENDMENT-1.md: python3 study/codex_codes.py data/codex/fields.json data/codex/codes.json

A line is a class or a word, and the fields. A name that ends with three dots stands for every field that starts so and isn't named itself; the longest one counts. There are no signs here: the form had to do as it was."""
import collections, json, sys

CODES = {
"file": """
say      AGENTS.md AGENTS.override.md .agents/skills/<name>/SKILL.md ~/.codex/memories/
decide   .codex/config.toml requirements.toml managed_config.toml ~/.codex/<profile>.config.toml rules/*.rules .agents/skills/<name>/agents/openai.yaml
perform  hooks.json .codex/agents/*.toml
layers   .codex-plugin/plugin.json .agents/plugins/marketplace.json""",
"config.toml": """
set      model review_model model_reasoning_effort plan_mode_reasoning_effort model_reasoning_summary model_verbosity service_tier model_catalog_json agents.default_subagent_model agents.default_subagent_reasoning_effort shell_environment_policy.set
set      memories.extract_model memories.consolidation_model memories.consolidation_service_tier
say      developer_instructions model_instructions_file compact_prompt experimental_compact_prompt_file skills.include_instructions tool_suggest... agents.interrupt_message agents.<name>.description memories.use_memories features.memories memories.version
say      features.rollout_budget.reminder_at_remaining_tokens
replace  model_context_window model_auto_compact_token_limit model_auto_compact_token_limit_scope model_post_turn_compact_threshold_percent skills.max_context_tokens apps.<id>.omit_tools_from mcp_servers.<id>.omit_tools_from
replace  mcp_servers.<id>.tool_input_schema_max_bytes mcp_servers.<id>.tools.<tool>.output_token_limit project_doc_max_bytes tool_output_token_limit shell_environment_policy... hooks.<Event>[].hooks[].additionalContextLimit
decide   approval_policy... approvals_reviewer auto_review.policy allow_login_shell allow_symlinked_codex_home sandbox_mode sandbox_workspace_write... windows.sandbox browser_use... computer_use... hooks default_permissions permissions...
decide   apps._default... apps.<id>.destructive_enabled apps.<id>.open_world_enabled apps.<id>.default_tools_enabled apps.<id>.approvals_reviewer apps.<id>.default_tools_approval_mode apps.<id>.tools... features.rollout_budget... features.network_proxy...
decide   mcp_servers.<id>.enabled_tools mcp_servers.<id>.disabled_tools mcp_servers.<id>.default_tools_approval_mode mcp_servers.<id>.tools.<tool>.approval_mode mcp_servers.<id>.tool_timeout_sec agents.max_concurrent_threads_per_session goals.max_goal_token_budget
decide   plugins.<plugin>.mcp_servers... features.fast_mode features.ultrafast_mode features.skill_mcp_dependency_install web_search
perform  mcp_servers... hooks.<Event>[]... agents agents.enabled memories... features.code_mode... features.view_image features.multi_agent features.goals features.shell_tool background_terminal_max_timeout tools.web_search
when     hooks.<Event>
layers   skills... apps.<id>.enabled apps._default.enabled features.apps features.hooks features.remote_plugin mcp_servers.<id>.enabled agents.<name>.config_file project_root_markers project_doc_fallback_filenames marketplaces... plugins...
layers   plugins.<plugin>.mcp_servers.<server>.enabled projects.<path>.trust_level
runner   model_provider openai_base_url oss_provider check_for_update_on_startup analytics.enabled log_dir sqlite_home mcp_optional_startup_grace_ms mcp_servers.<id>.required mcp_servers.<id>.startup_readiness mcp_servers.<id>.startup_timeout_sec mcp_servers.<id>.startup_timeout_ms
runner   features.prefer_mxc features.gateway_setup_wizard features.shell_snapshot features.enable_request_compression features.mcp_lazy_stdio_startup features.prevent_idle_sleep model_providers... history... thread_unload_delay_secs otel... tui.resume_cwd
runner   chatgpt_base_url cli_auth_credentials_store mcp_oauth_credentials_store mcp_oauth_callback_port mcp_oauth_callback_url forced_login_method forced_chatgpt_workspace_id
runner   features.network_proxy.proxy_url features.network_proxy.socks_url permissions.<name>.network.proxy_url permissions.<name>.network.socks_url
person   notify feedback.enabled file_opener desktop... tui tui... hide_agent_reasoning show_raw_agent_reasoning notice... suppress_unstable_features_warning
label    permissions.<name>.description model_providers.<id>.name
gone     instructions personality features.personality features.context_management.experimental_mode agents.max_threads features.unified_exec experimental_use_unified_exec_tool features.web_search features.web_search_cached features.web_search_request
gone     shell_environment_policy.exclude shell_environment_policy.include_only disable_paste_burst""",
"requirements.toml": """
set      model_catalog_json models...
say      additional_developer_instructions
replace  browser_use.extension... hooks.<Event>[].hooks[].additionalContextLimit
decide   allow_login_shell allowed_approval_policies allowed_approvals_reviewers guardian_policy_config auto_review... allowed_permission_profiles... default_permissions permissions... allowed_sandbox_modes windows... remote_sandbox_config... allowed_web_search_modes
decide   allow_local allow_remote_control allow_browser_and_computer_use browser_use... computer_use... network_proxy... hooks apps.<id>.tools.<tool>.approval_mode rules... features... in_app_browser...
perform  hooks.<Event>[]... features.workspace_dependencies
when     hooks.<Event>
layers   config_server config_server.base_url allow_managed_hooks_only features.plugin_sharing features.plugins features.remote_plugin features.apps hooks.managed_dir hooks.windows_managed_dir mcp_servers... plugins... marketplaces... apps apps.<id>.enabled
runner   config_server.oauth... sqlite_home unsafe_enforce_sqlite_journal_mode log_dir check_for_update_on_startup allowed_login_methods allowed_chatgpt_workspaces cli_auth_credentials_store chatgpt_base_url enforce_residency model_provider model_providers... application... otel...
runner   network_proxy.http_port network_proxy.socks_port features.in_app_updates features.api_key_cyber_access_programs
person   feedback... allow_appshots features.in_app_chat features.in_app_dictation features.in_app_voice features.pets features.pets_creation features.realtime_conversation features.browser_annotation_api""",
"hook event": """
say      SubagentStart
decide   PreToolUse PermissionRequest PreCompact UserPromptSubmit SubagentStop Stop
perform  SessionStart SessionEnd PostToolUse PreModelRequest PostModelRequest PostCompact Interrupt""",
"skill": """
when     name
say      description
decide   policy.allow_implicit_invocation
perform  dependencies...
person   interface...
label    dependencies.description""",
"agent": """
perform  name
say      description developer_instructions""",
"command rule": """
decide   decision
when     pattern
say      justification
label    match not_match"""}
WORDS = {"say", "set", "decide", "replace", "perform", "when"}


def code(kind, name):
    whole = {}; starts = {}
    for line in CODES[kind].strip().splitlines():
        word, *these = line.split()
        for n in these: d = starts if n.endswith("...") else whole; n = n.removesuffix("..."); assert n not in d, (kind, n); d[n] = word
    return whole.get(name) or starts[max((s for s in starts if name.startswith(s)), key=len)]


def main(fields, out):
    names = [(f["kind"], f["name"]) for f in json.load(open(fields))["fields"]]; rows = []
    for kind, text in CODES.items():
        for n in (n for line in text.strip().splitlines() for n in line.split()[1:]): assert any(k == kind and (m.startswith(n[:-3]) if n.endswith("...") else m == n) for k, m in names), (kind, n)
    for kind, name in names: word = code(kind, name); rows.append({"kind": kind, "name": name, "change": "run" if word in WORDS else word, "word": word if word in WORDS else None, "missing": None})
    json.dump(rows, open(out, "w"), indent=0); c = collections.Counter; print(len(rows), c(r["change"] for r in rows).most_common(), c(r["word"] for r in rows if r["word"]).most_common(), sep="\n")


if __name__ == "__main__": main(*sys.argv[1:])
