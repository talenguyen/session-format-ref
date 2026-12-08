"""Catalogue of Claude Code session-log (JSONL) record types.

Single source of truth: CATALOGUE.md and schema/*.json are generated from this
file by tools/gen.py. Every entry cites public parsers only (never real
sessions). 'req' = fields every cited parser treats as present; 'opt' =
fields seen in at least one parser. Types: str int bool obj list any.
"""

PC_ENT = "https://github.com/d1ll0n/parse-cc/blob/HEAD/src/types/entries.ts"
PC_ATT = "https://github.com/d1ll0n/parse-cc/blob/HEAD/src/types/attachments.ts"
PC_CON = "https://github.com/d1ll0n/parse-cc/blob/HEAD/src/types/content.ts"
CCL = "https://github.com/daaain/claude-code-log/blob/HEAD/claude_code_log/models.py"
AV = "https://github.com/kenn-io/agentsview/blob/HEAD/internal/parser/claude.go"

_BASE = {"uuid": "str", "parentUuid": "any", "timestamp": "str", "sessionId": "str",
         "isSidechain": "bool", "agentId": "str", "cwd": "str", "version": "str",
         "userType": "str", "gitBranch": "str"}

# kind: entry | attachment | system-subtype | content-block
CATALOGUE = [
 dict(kind="entry", id="user", req={"message": "obj"},
      opt={**_BASE, "isMeta": "bool", "isCompactSummary": "bool", "toolUseResult": "any",
           "sourceToolUseID": "str", "sourceToolAssistantUUID": "str"},
      src=[PC_ENT, CCL, AV], note="Human turn or tool results fed back. 'version' is optional: Remote Control entries omit it (claude-code-log #431)."),
 dict(kind="entry", id="assistant", req={"message": "obj"},
      opt={**_BASE, "requestId": "str"}, src=[PC_ENT, CCL, AV],
      note="message carries id, model, content[], stop_reason, usage."),
 dict(kind="entry", id="system", req={}, opt={**_BASE, "subtype": "str", "content": "str",
      "level": "str", "isMeta": "bool", "durationMs": "int"}, src=[PC_ENT, CCL, AV],
      note="Harness events; see system subtypes below. Unknown subtypes must be tolerated."),
 dict(kind="entry", id="summary", req={"summary": "str", "leafUuid": "str"}, opt={},
      src=[PC_ENT, CCL], note="Compaction summary; no uuid chain."),
 dict(kind="entry", id="ai-title", req={"aiTitle": "str", "sessionId": "str"}, opt={},
      src=[CCL, AV], note="Session-level; last one wins."),
 dict(kind="entry", id="custom-title", req={"customTitle": "str", "sessionId": "str"}, opt={},
      src=[PC_ENT, AV], note="User-set title (rename)."),
 dict(kind="entry", id="agent-name", req={"agentName": "str", "sessionId": "str"}, opt={},
      src=[PC_ENT], note="Session-level."),
 dict(kind="entry", id="agent-setting", req={}, opt={}, src=[AV, CCL],
      note="Fields not documented by any cited parser; parsers only skip it or keep it for DAG continuity."),
 dict(kind="entry", id="last-prompt", req={"lastPrompt": "str"}, opt={"sessionId": "str", "timestamp": "str"},
      src=[PC_ENT], note="Session-level."),
 dict(kind="entry", id="permission-mode", req={"permissionMode": "str", "sessionId": "str"}, opt={},
      src=[PC_ENT], note="Session-level."),
 dict(kind="entry", id="queue-operation", req={"operation": "str"}, opt={"timestamp": "str", "sessionId": "str", "content": "str"},
      src=[PC_ENT, CCL, AV], note="operation values in claude-code-log: enqueue, dequeue, remove, popAll."),
 dict(kind="entry", id="file-history-snapshot", req={"messageId": "str", "snapshot": "obj"}, opt={"isSnapshotUpdate": "bool"},
      src=[PC_ENT], note="snapshot.trackedFileBackups maps path -> {backupFileName, version, backupTime}."),
 dict(kind="entry", id="progress", req={}, opt={**_BASE, "data": "obj", "parentToolUseID": "str", "toolUseID": "str"},
      src=[PC_ENT, CCL, AV], note="Async hook / agent progress; may participate in the uuid chain."),
 dict(kind="entry", id="attachment", req={"attachment": "obj"}, opt=dict(_BASE),
      src=[PC_ENT, CCL, AV], note="Harness-side metadata; attachment.type selects the payload (see attachment types)."),
 dict(kind="entry", id="pr-link", req={"prNumber": "int", "prUrl": "str", "prRepository": "str"},
      opt={"sessionId": "str", "timestamp": "str"}, src=[PC_ENT, AV], note="Session-level."),
 dict(kind="entry", id="worktree-state", req={"worktreeSession": "obj"}, opt={"sessionId": "str"},
      src=[PC_ENT], note="worktreeSession: sessionId, worktreeName, worktreePath, worktreeBranch, originalBranch, originalCwd, originalHeadCommit."),
 dict(kind="entry", id="cost-state", req={}, opt={"totalCostUSD": "any", "modelUsage": "obj", "hasUnknownModelCost": "bool"},
      src=[AV], note="Running cost snapshot; can be followed by an empty snapshot."),
 # system subtypes
 dict(kind="system-subtype", id="init", req={}, opt={}, src=[PC_ENT], note="Session started."),
 dict(kind="system-subtype", id="turn_duration", req={}, opt={"durationMs": "int"}, src=[PC_ENT], note="Wall-clock time of a model turn."),
 dict(kind="system-subtype", id="local_command", req={}, opt={"content": "str"}, src=[PC_ENT], note="Slash command run locally."),
 dict(kind="system-subtype", id="stop_hook_summary", req={}, opt={"hasOutput": "bool", "hookErrors": "list", "hookInfos": "list", "preventedContinuation": "bool"},
      src=[PC_ENT, CCL], note="Aggregated stop-hook output."),
 dict(kind="system-subtype", id="compact_boundary", req={}, opt={"compactMetadata": "obj", "logicalParentUuid": "str"},
      src=[CCL], note="Starts a fresh chain (parentUuid null); compactMetadata has preTokens, trigger, postTokens, durationMs."),
 # attachment payloads
 dict(kind="attachment", id="deferred_tools_delta", req={}, opt={"addedNames": "list", "addedLines": "list", "removedNames": "list"}, src=[PC_ATT, CCL], note=""),
 dict(kind="attachment", id="skill_listing", req={}, opt={"content": "str", "skillCount": "int", "isInitial": "bool"}, src=[PC_ATT], note=""),
 dict(kind="attachment", id="hook_success", req={}, opt={"hookName": "str", "hookEvent": "str", "command": "str", "stdout": "str", "stderr": "str", "exitCode": "int", "durationMs": "int", "content": "str", "toolUseID": "str"}, src=[PC_ATT, CCL], note=""),
 dict(kind="attachment", id="hook_additional_context", req={}, opt={"hookName": "str", "hookEvent": "str", "toolUseID": "str", "content": "list"}, src=[PC_ATT, CCL], note="content is a list of lines."),
 dict(kind="attachment", id="hook_system_message", req={}, opt={"hookName": "str", "hookEvent": "str", "toolUseID": "str", "content": "str"}, src=[PC_ATT], note=""),
 dict(kind="attachment", id="hook_blocking_error", req={}, opt={}, src=[CCL], note="Named in claude-code-log docs; fields not documented."),
 dict(kind="attachment", id="hook_non_blocking_error", req={}, opt={}, src=[CCL], note="Named in claude-code-log docs; fields not documented."),
 dict(kind="attachment", id="command_permissions", req={}, opt={"allowedTools": "list"}, src=[PC_ATT], note=""),
 dict(kind="attachment", id="opened_file_in_ide", req={}, opt={"filename": "str"}, src=[PC_ATT], note=""),
 dict(kind="attachment", id="selected_lines_in_ide", req={}, opt={"filename": "str", "displayPath": "str", "ideName": "str", "lineStart": "int", "lineEnd": "int", "content": "str"}, src=[PC_ATT], note=""),
 dict(kind="attachment", id="queued_command", req={}, opt={"content": "any"}, src=[PC_ATT, CCL], note=""),
 # content blocks
 dict(kind="content-block", id="text", req={"text": "str"}, opt={}, src=[PC_CON, CCL], note=""),
 dict(kind="content-block", id="thinking", req={"thinking": "str"}, opt={"signature": "str"}, src=[PC_CON, CCL], note=""),
 dict(kind="content-block", id="tool_use", req={"id": "str", "name": "str", "input": "obj"}, opt={}, src=[PC_CON, CCL], note=""),
 dict(kind="content-block", id="tool_result", req={"tool_use_id": "str"}, opt={"content": "any", "is_error": "bool"}, src=[PC_CON, CCL], note="content is a string or a block list."),
 dict(kind="content-block", id="image", req={"source": "obj"}, opt={}, src=[PC_CON, CCL], note="source.type: base64 (media_type, data) or ref."),
]

# Types seen in a real-world census but in no cited public parser.
# Deliberately NOT in CATALOGUE: add only when a public source confirms them.
UNCONFIRMED = ["api-request", "api-request-blob", "atis-latch", "session-owner"]
