"""Sorts every field name of data/names.json into the five kinds of the protocol, and writes data/fields.json: python3 study/sort.py

The first pattern that fits the whole name decides, from top to bottom. A name that none fits stops the program, so nothing is left out in silence.
"""
import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent.parent
KINDS = [
    # Labels that would be caught below by a more general word.
    ("label", r".*(display_|show_|icon|brand_color|_hint|user_facing|short_description|websiteUrl|documentation_url|orig_index|category|kind_|resultType|handler_type|config_type|document_type|media_type|mimeType|content_format|operation\.name|session_source).*|"
              r"\$schema|jsonrpc|_meta|meta|metadata_?|custom_(meta)?data|extra(_args|_body|_headers|_query)?|extensions?|labels?|tags|notes|annotations|title|identifier|unit|kind|type|display|modified_fields|data|raw|raw_item|payload|body|namespace|schema_version|_schema_version|serde|v|info|details|"
              r"additional_details|value|values|item|items|entries|part|parts|header|groupId|groups?|size|protected|properties_|name|description|event|msg|params|method|update|sessionUpdate|frame|chunk|index|.*_index|line|line_range|priority|subject|options|optionId|(agent|main_agent|skill)\.description|tool\.type"),
    # Written before the run: what the model gets, or what happens to its answer.
    ("rule", r"(base_|global_|static_|system_|realtime_(start|end)_)?instructions?(_ref)?|systemPrompt|system|prompt\.(name|version|variables|variables_ref)|default_prompt|personality|"
             r"tools?|tool_(ids|rules|choice|execution|needs_approval|use_behavior|error_formatter|name_collision_policy|not_found_behavior|thread_pool_config|exec_environment_variables|namespace|lookup_key|origin)|tool\.(definitions|definitions_ref|description|name)|allowed_tools|dynamic_tools|direct_only_tool_namespaces|include_server_in_tool_names|"
             r"_constructed_mode_tools|(in|out)putSchema|(input|output|response)_schema|output_type|response_format|requestedSchema|required|properties|convert_schemas_to_strict|skills?|skill\.(name|resource\.name|source\.uri)|skill_approval|mcp_?[sS]ervers?|mcp_config|mcp_elicitations|(stdio|http)_(config|options)|command|args|availableCommands|"
             r"hooks|.*_callback|.*_guardrails?|.*guardrail_(blocked_message|input_format)|guardian|handoffs|handoff_(description|history_mapper|input_filter)|nest_handoff_history|(sub_?agents|agents|agent|graph)|disallow_transfer.*|multi_agent_version|supports_.*|planner|code_executor|node|route|goto|"
             r"approval_(mode|policy)|approvals_reviewer|requested_approvals_reviewer|(_)?sandbox(_approval|_policy)?|windows_sandbox_level|.*permission_profile|request_permissions|(network|filesystem)_restricted|writable_roots|.*workspace_roots|root|additionalDirectories|read_only(_subpaths)?|network_proxy|(http|socks)_addr|rules|security_.*|scheme|scope|isolation_scope|"
             r"model|model_(name|settings|provider|provider_id)|normal_model_slug|faster_model|(_)?DEFAULT_(LIVE_)?MODEL|_default(_live)?_model|provider|provider\.name|llm_config|embedding_config|parameters|temperature|top_[pk]|(top_)?logprobs|frequency_penalty|presence_penalty|max_tokens|verbosity|store|include_usage|response_include|"
             r"request\.(choice\.count|encoding_formats|frequency_penalty|max_tokens|model|presence_penalty|reasoning\.level|seed|service_tier|stop_sequences|stream|temperature|top_[kp])|reasoning(_effort|_budget)?|effort|_updated_effort|service_tier|spawn_service_tier_override|inherited_service_tier|generate_content_config|prompt_cache_(options|retention)|"
             r"parallel_tool_calls|parallel_worker|max_parallel_workers|_?max_(turns|llm_calls)|max_(attempts|interval|files_open|message_buffer_length)|min_message_buffer_length|message_buffer_autoclear|per_file_view_window_char_limit|initial_interval|backoff_factor|jitter|retry(_on)?|timeout|limit|individual_limit|token_budget|"
             r"context_(management|window_compression)|compaction_settings|truncation|include_(contents|thoughts_from_other_agents|startup_context)|call_model_input_filter|session_(input_callback|settings|resumption)|history_(config|mode|length)|get_session_config|reset_tool_choice|reasoning_item_id_policy|_reasoning_item_id_policy|_allow_bare_name_alias|"
             r"memory_mode|enable_.*|collaboration_mode(_kind)?|mode|configOptions|configId|currentValue|config|(session_|thread_)settings|proactivity|support_cfc|streaming(_mode)?|(speech|avatar|translation|realtime_input|input_audio_transcription|output_audio_transcription)(_config)?|response_modalities|(default_|accepted_)?(input|output)_modes|output_modality|voices|explicit_vad_signal|"
             r"save_.*|preserve_.*|trace_include_sensitive_data|tracing(_disabled)?|telemetry|_auto_previous_response_id|codex_response.*|(client_managed|delegation).*|sleeptime.*|manager_(config|type)|run|run_config|strategy|key_func|ttl|cache|return_immediately|push_notifications|task_push_notification_config|flush_transcript_tail_on_session_end|"
             r"execution_mode|failure_error_function|multi_agent_group|set_model_response|is_template|(base_)?template_(id|name)|guardian_retention|disabled_plugin_ids|selected_capability_roots|enabled|termination_token|output_key|use_cases|examples|tool_origin|recipient|skip_summarization|(set_model_)response_schema|target|review_target|parent_config"),
    # The model itself, or the world.
    ("given", r"environments?|environment_(name|cwd|id)|file_environment|spawn_environment_ids|os|os_version|arch|shell|cwd|root_dir|vcs|git|branch|commit|commit_hash|dirty|diff|repo_uri|repository_url|timezone|request_country|(model_)?context_window(_tokens)?|(supported_)?modalit(y|ies)|supported_(interfaces|modalities)|capabilities|"
              r"provider_.*|protocol_(version|binding)|transport|server(_name|_type|_url)?|credentials|secrets|existing_call_auth|account_scoped|plan_type|has_credits|credits|balance|unlimited|rate_limit.*|(primary|secondary)|(used|remaining)_percent|window_minutes|resets_at|spend_control_reached|cyber_access_program|dependencies|cli_version|"
              r"files?|files_agents|folder_ids|sources?|source_(url|path|ids)|data_source\.id|resource|artifacts?|artifact_delta|artifact_update|blobs?|channels|num_channels|sample_rate|samples_per_channel|entity_id|organization|tenant|app_name|project_id|identities|embedding|connector_id|builtin|plugin_id|network_.*|managed_group|sdp|extended_agent_card|"
              r"openWorldHint|readOnlyHint|destructiveHint|idempotentHint|read_only_hint|compHash|comp_hash|audio(_.*)?|local_audio|engine_.*|transparent_background"),
    # What happened at one step.
    ("event", r"_?(original_|pending_|initial_)?(input|output)(_items|_queue|_input)?|(input|output)\.messages(_ref)?|(last_)?messages?|message_.*|prompt|text|text_elements|content|contents|content_items|query|questions|(raw|interaction_|inputResponses)(Input|Output|input)?|inputResponses|arguments|_omitted_mcp_arguments|rawOutput|result|results|structuredContent|"
              r"tool_?(calls?|Call|returns)|tool\.call\.(arguments|arguments_ref|result|result_ref)|actions?|action_name|changes|unified_diff|stdin|stdout|stderr|aggregated_output|exit_code|error(ed|_type)?|errors|isError|is_err|codex_error_info|failed|failure|success|incomplete_error|on_error|.*timestamp|.*_(at|at_ms|time|date)|timestamp_.*|ts|updatedAt|lastModified|"
              r"approvals?|approve|approval_.*|decision|authority|reviewer|denial_reason|auto_approved|rejected|outcome|requested_(tool_confirmations|auth_configs)|requests|principal|user_id|author|role|created_by_id|last_updated_by_id|creator_.*|sender_id|originator|executor|"
              r"(.*_)?tokens(_details)?|cache.*tokens.*|usage\..*|token\.modality|token_ids|(prompt|completion)_token_ids|cost(_usd|_source)?|granular|compaction|compacted_content|conversation\.compacted|boundary|reasoning_summary|thoughts|encrypted_content|signatures?|citations|cited_text|memory_citation|"
              r"response(\..*)?|_model_responses|_last_processed_response|model_input_context|realtime_active|stop_reason|end_turn|end_of_agent|turn_complete|interrupts?|interrupted|cancel(led)?|steer|incoming|outgoing|resume|_?plan|goal|objective|reasons?|.*_reason|explanation|detailed_explanation|trigger|trigger_turn|delivery|escalate|"
              r"transfer.*|to_model|from_model|modification|moderat(ed|ion)|misalignment|findings|verifications|evaluation\..*|confidence_score|overall_.*|review_output|prompt_wellbeing_results|proposed_.*|retrieval\..*|memory\.(query|records?|record\..*).*|memory\.query\..*|images?|image_.*|local_images?|input_images|revised_prompt|video|"
              r"render_ui_widgets|parsed_cmd|(deleted|inserted)_lines|uri|url|uriTemplate|path|absolute_file_path|location|locations|code_location|code|invocation|before|after|pending_writes|arg|sessions|phase|task_detached|canonical|redactions|status_message|_mcp_request_id|_pending_.*|_.*guardrail_results|_accepted_tool_result_digests|request_usage_entries|.*_transcript|finish_reasons|toolUse|elicitation|"
              r"audience|requestState|request\.stream_cursor|response_cached|backend_reasoning_status|append|output\.type|initial_items|(pending_)?approval|full|complete|default_v[12]|v[123]"),
    # What can be computed from the others.
    ("worked out", r".*(total|count|num_)(_.*)?|counters_.*|.*_count|_?.*state(_.*)?|status(es)?|status_update|agent_statuses|agent_state|state_delta|summary|summarized|history(_.*)?|usage|usage_metadata|(raw|last|turn|thread|total|preserve_raw)_(token_)?usage|token_usage|tokens_used|time_used_seconds|duration(_.*)?|.*duration_ms|time_to_first.*|metrics|final_metrics|"
                   r"_?current_(agent|step|turn)|_generated_.*|_session_items|_context|_nested_history.*|.*checkpoint.*|channel_(values|versions)|versions_seen|updated_channels|next|tasks?|step|steps|.*_depth|progress|used|completed|last_(chunk|agent_message|run.*|token_usage|stop_reason)|size_bytes|original_bytes|digest|(start|end)_byte_offset|"
                   r"memory|blocks?|(shared_)?block_ids|in_context_message_ids|trajector(y|ies)|session|events|child_trajectory_ids|ancestor_trajectory_ids|manifest|(first|last)_step_id|event_id_(start|end)|step_id_(start|end)|turn_attribution|active_transcript|.*record_bytes|retry_count|codex_rollout_budget_units|last_usage_includes_reasoning|"
                   r"start|end|start_before|end_ordinal_exclusive|.*_ordinal(_exclusive)?|_terminal_unrecoverable|_session_write_in_progress|_tool_use_tracker_snapshot|_unstored_event_count|_stored_event_ids|_configuration_updates|ready|results_|protected_.*|requires_.*|_requires_.*|thread_token_usage|tokens_(before|after)|_handoff_guardrails_pending|delta|stream|cursor|nextCursor|replayFrom|retrieval_"),
    # Numbers, names and versions.
    ("label", r".*(id|ids|Id|Ids|ID)|.*\.(id|root)|.*(_name|_nickname|_slug|_path|_type|_ref|_uri|_prefixes|_prefix|_token|_seq|_marker|_version|Key|Token)|.*version|seq|hidden|hash|parents?|PARENT|parent_.*|receiver_agents?|.*_role|filename|script_path|process_id|traceparent|tracestate|trace_metadata|workflow_name|attached_thread|"
              r"invocation_id|record|sidecar|new_agent_.*|_model_cache|node_info|_agent_ref|show_.*|interface|other_recipients|thread_source|origin|blob|total|num_.*|_resolved_tool_name|_starting_agent|_storage_update_marker|client_.*|mcp_app_.*|otid|quality|frame_.*|_source_agent_ref|(source|target)_agent|(main_)?agent\.name|(file_id|local_image)_details|internal_chat_message_metadata_passthrough|deployment_id|progressToken|attest_realtime_origin|meta_"),
]


def kind(name):
    return next((k for k, p in KINDS if re.fullmatch(p, name)), None)


def main():
    names = json.loads((HERE / "data/names.json").read_text())["names"]
    out = {n: {"systems": s, "kind": kind(n)} for n, s in names.items()}
    left = [n for n, v in out.items() if v["kind"] is None]
    assert not left, f"{len(left)} names have no kind yet: {' '.join(left)}"
    count = collections.Counter(v["kind"] for v in out.values())
    (HERE / "data/fields.json").write_text(json.dumps({"count": dict(count), "names": out}, indent=0, sort_keys=True) + "\n")
    print(dict(count), len(out))


if __name__ == "__main__":
    main()
