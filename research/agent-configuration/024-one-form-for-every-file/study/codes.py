#!/usr/bin/env python3
"""My classification of every field, by the rules of PROTOCOL.md: python3 study/codes.py data/fields.json data/codes.json

A line is: the class or the word, a sign for what the form of study 023 was missing, and the fields.
    <  a change of what goes in, not only an addition        !  something that starts by itself        @  a rule about what somebody other than the model does
"""
import collections, json, sys

CODES = {
"settings.json": """
set      alwaysThinkingEnabled effortLevel fallbackModel fastMode model modelSettings switchModelsOnFlag env pluginConfigs
say      language outputStyle ultracode autoMemoryDirectory autoMemoryEnabled claudeMd attribution includeGitInstructions attribution.commit attribution.pr attribution.sessionUrl workflowSizeGuideline
decide   autoMode autoMode.classifyAllShell permissions useAutoModeDuringPlan permissions.allow permissions.ask permissions.deny permissions.additionalDirectories permissions.blockReadsOutsideWorkingDirectories permissions.blockWritesOutsideWorkingDirectories
decide   permissions.defaultMode permissions.denyInsteadOfPrompting sandbox sandbox.enabled sandbox.failIfUnavailable sandbox.autoAllowBashIfSandboxed sandbox.allowUnsandboxedCommands sandbox.filesystem sandbox.filesystem.allowWrite sandbox.filesystem.denyWrite
decide   sandbox.filesystem.denyRead sandbox.filesystem.allowRead sandbox.filesystem.ask sandbox.filesystem.disabled sandbox.enableWeakerNestedSandbox sandbox.enableWeakerNetworkIsolation sandbox.allowAppleEvents sandbox.allowNestedUserNamespaces
decide   sandbox.allowNewRepositories sandbox.credentials sandbox.credentials.preset sandbox.credentials.files sandbox.credentials.sigv4 sandbox.network sandbox.network.allowUnixSockets sandbox.network.allowAllUnixSockets sandbox.network.allowLocalBinding
decide   sandbox.network.allowMachLookup sandbox.network.allowedDomains sandbox.network.deniedDomains sandbox.network.strictAllowlist askUserQuestionTimeout dialogExpiry disableWorkflows enableWorkflows hooks isolatePeerMachines agentPushNotifEnabled enableArtifact
decide   allowMobileSimulatorToolsOutsideSandbox browserExternalPageTools disableBrowserExternalNavigation disableMobileSimulatorTools skipWebFetchPreflight
decide@  availableModels availableModelsMatch deniedModels enforceAvailableModels maxEffortLevel disableAutoMode permissions.disableBypassPermissionsMode respondToBashCommands allowedChannelPlugins channelsEnabled crossSessionInbound disableAgentView disableRemoteControl
replace  sandbox.credentials.envVars sandbox.credentials.allowPlaintextInject sandbox.credentials.awsPairs
replace< autoCompactEnabled autoCompactWindow idleCompaction bashOutputMaxChars skillListingBudgetFraction skillListingMaxDescChars
perform  advisorModel sandbox.excludedCommands managedMcpServers worktree worktree.baseRef worktree.symlinkDirectories worktree.sparsePaths worktree.bgIsolation worktree.location disableWindowsBashCommandSplit autoConnectIde claudeInChromeDefaultEnabled
perform@ defaultShell
perform! autoContinueAtUsageLimit
when     workflowKeywordTriggerEnabled
layers   allowManagedPermissionRulesOnly sandbox.filesystem.allowManagedReadPathsOnly sandbox.network.allowManagedDomainsOnly claudeMdExcludes allowManagedHooksOnly disableAllHooks disableBundledSkills skillOverrides syncClaudeAiSkills syncClaudeAiPlugins
layers   blockedMarketplaces disableCommandPluginSources strictKnownMarketplaces strictPluginOnlyCustomization strictPluginOnlyCustomization.skills strictPluginOnlyCustomization.agents strictPluginOnlyCustomization.hooks strictPluginOnlyCustomization.mcp
layers   enabledPlugins extraKnownMarketplaces prependPlugins appendPlugins allowAllClaudeAiMcps allowClaudeInChromeWithManagedMcp allowedMcpServers allowManagedMcpServersOnly deniedMcpServers desktopMcpServersListScope disableDirectMcpSkills
layers   disableClaudeAiConnectors disabledMcpjsonServers enableAllProjectMcpServers enabledMcpjsonServers agent disableSideloadFlags forceRemoteSettingsRefresh managedSourcesBehavior parentSettingsBehavior policyHelper policyHelper.path policyHelper.timeoutMs
layers   policyHelper.refreshIntervalMs wslInheritsWindowsSettings
runner   modelOverrides promptCacheTtl subagentPromptCacheTtl fastModePerSessionOptIn sandbox.ripgrep sandbox.bwrapPath sandbox.socatPath sandbox.network.httpProxyPort sandbox.network.socksProxyPort sandbox.network.tlsTerminate precomputeCompactionEnabled
runner   plansDirectory allowedHttpHookUrls httpHookAllowedEnvVars disableSkillShellExecution processWrapper disableDeepLinkRegistration disableDesktopLocalSessions remote.defaultEnvironmentId remoteControlAtStartup sshConfigs sshHostAllowlist sshHostCommands
runner   allowedAdminConsoleOrgUUIDs allowedProviders allowNestedModelAccessUnderForceLogin apiKeyHelper awsAuthRefresh awsCredentialExport customHeadersHelper enforceAnthropicSignIn forceLoginMethod forceLoginGatewayUrl forceLoginOrgUUID gatewayInternalNetworks
runner   gcpAuthRefresh inferenceIdpOidc otelHeadersHelper autoUpdatesChannel minimumVersion requiredMaximumVersion requiredMinimumVersion attributionProject attributionProjectPolicy cleanupPeriodDays desktopSessionCleanupPeriodDays autoInstallIdeExtension
person   modelPicker modelPricing showThinkingSummaries skipDangerousModePermissionPrompt sandbox.ignoreViolations fileCheckpointingEnabled autoScrollEnabled axScreenReader bashEditDiffEnabled companyAnnouncements editorMode emojiCompletionEnabled fileSuggestion
person   footerLinksRegexes maxProseWidth prefersReducedMotion promptSuggestionEnabled respectGitignore showClearContextOnPlanAccept showTurnDuration spellcheck spinnerTipsEnabled spinnerTipsOverride spinnerVerbs statusLine syntaxHighlightingDisabled
person   terminalProgressBarEnabled terminalTitleFromRename theme timeFormat timeZone tui verbose viewMode vimInsertModeRemaps voice wheelScrollAccelerationEnabled prUrlTemplate pluginSuggestionMarketplaces pluginTrustMessage teammateMode awaySummaryEnabled
person   disableRemotePreviewScripts inputNeededNotifEnabled preferredNotifChannel feedbackSurveyRate copyFullResponse copyOnSelect defaultToAgentsView diffTool externalEditorContext leftArrowOpensAgents prStatusFooterEnabled showNotificationPreviews
gone     skipAutoPermissionPrompt taskOutputMaxChars keybindingFlavor voiceEnabled includeCoAuthoredBy disableArtifact feedbackDrafts permissionExplainerEnabled teammateDefaultModel""",
"skills": """
when     name paths
say      description when_to_use arguments
set      model effort
decide   disable-model-invocation allowed-tools disallowed-tools hooks
decide@  user-invocable
perform  context agent background shell
person   argument-hint
label    metadata license compatibility""",
"agents": """
perform  name mcpServers background isolation
say      description skills memory initialPrompt
set      model effort
decide   tools disallowedTools permissionMode hooks
stop     maxTurns
replace< autoCompactWindow
layers   omitClaudeMd
runner   experimental
person   color""",
"output-styles": """
label    name
person   description
say      keep-coding-instructions
layers   force-for-plugin""",
"rules": """
when     paths""",
"hook event": """
say      SubagentStart PostModelSwitch InstructionsLoaded
decide   PreSkillShellCommand PreToolUse PermissionRequest PermissionDenied SubagentStop TaskCreated TaskCompleted Stop TeammateIdle PreCompact
decide@  UserPromptSubmit UserPromptExpansion ConfigChange PreModelSwitch Elicitation
replace@ ElicitationResult
perform  WorktreeCreate WorktreeRemove
perform! SessionStart Setup PostToolUse PostToolUseFailure PostToolBatch StopFailure Interrupt CwdChanged DirectoryAdded FileChanged PostCompact SessionEnd
person   MessageDisplay Notification""",
"mcp server": """
perform  type command args env url headers headersHelper oauth
say      alwaysLoad""",
"language server": """
perform  command extensionToLanguage args transport env initializationOptions settings workspaceFolder startupTimeout shutdownTimeout requestTimeout restartOnCrash maxRestarts
say      diagnostics""",
"monitor": """
label    name
perform! command
person   description
when     when""",
"plugin": """
label    $schema author homepage repository license keywords types experimental.evals
person   description experimental.themes
layers   engines skills agents outputStyles workflows
decide   network
perform! experimental""",
"file": """
say      CLAUDE.md CLAUDE.local.md AGENTS.md rules/*.md skills/<name>/SKILL.md commands/*.md output-styles/*.md agent-memory/<name>/ projects/<project>/memory/
decide   settings.json settings.local.json
perform  .mcp.json .worktreeinclude agents/*.md workflows/*.js
layers   managed-settings.json
runner   ~/.claude.json
person   keybindings.json themes/*.json"""}
WORDS, SIGNS = {"say", "set", "stop", "decide", "replace", "perform", "when"}, {"<": "change what goes in", "!": "start by itself", "@": "somebody other than the model"}


def main(fields, out):
    names = [(f["kind"], f["name"]) for f in json.load(open(fields))["fields"]]; codes = {}
    for kind, lines in CODES.items():
        for line in lines.strip().splitlines():
            code, *these = line.split()
            for n in these: assert (kind, n) in names and (kind, n) not in codes, (kind, n); word = code.rstrip("<!@"); codes[kind, n] = {"kind": kind, "name": n, "change": "run" if word in WORDS else word, "word": word if word in WORDS else None, "missing": SIGNS.get(code[len(word):])}
    left = [n for n in names if n not in codes]; assert not left, left
    rows = [codes[n] for n in names]; json.dump(rows, open(out, "w"), indent=0); c = collections.Counter
    print(len(rows), c(r["change"] for r in rows).most_common(), c(r["word"] for r in rows if r["word"]).most_common(), c(r["missing"] for r in rows if r["missing"]), sep="\n")


if __name__ == "__main__": main(*sys.argv[1:])
