#!/usr/bin/env python3
"""Fail closed around the active reviewer collaboration lifecycle."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Optional


STATE_DIRECTORY_ENV = "DW_COLLABORATION_GUARD_STATE_DIR"
DEFAULT_STATE_DIRECTORY = "development-workflow-collaboration-guard"
VERDICT_PATTERN = re.compile(r"\b(APPROVED|CHANGES_REQUESTED|BLOCKED)\b")
SPAWN_TOOLS = {"spawn_agent", "Agent", "collaboration.spawn_agent"}
FOLLOWUP_TOOLS = {"followup_task", "collaboration.followup_task"}
WAIT_TOOLS = {"wait_agent", "collaboration.wait_agent"}
WRONG_FOLLOWUP_TOOLS = {"functions.followup_task"}
WRONG_WAIT_TOOLS = {"wait", "functions.wait"}
EXEC_TOOLS = {"Bash", "functions.exec"}


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))


def deny(reason: str) -> None:
    emit(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }
        }
    )


def block(reason: str, event: str) -> None:
    payload: dict[str, Any] = {"decision": "block", "reason": reason}
    if event == "PostToolUse":
        payload["hookSpecificOutput"] = {
            "hookEventName": "PostToolUse",
            "additionalContext": reason,
        }
    emit(payload)


def state_directory() -> Path:
    override = os.environ.get(STATE_DIRECTORY_ENV)
    if override:
        return Path(override)
    return Path(tempfile.gettempdir()) / DEFAULT_STATE_DIRECTORY


def state_path(session_id: str) -> Path:
    digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
    return state_directory() / f"{digest}.json"


def load_state(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError):
        return {
            "expected": "uncertain",
            "uncertainty_reason": "collaboration guard state is unreadable",
        }
    return payload if isinstance(payload, dict) else {}


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_text(
        json.dumps(state, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def explicit_error(response: object) -> bool:
    if not isinstance(response, dict):
        return False
    if response.get("isError") is True or response.get("error"):
        return True
    status = response.get("status")
    return isinstance(status, str) and status.casefold() in {"error", "failed"}


def reviewer_request(tool_input: object) -> bool:
    if not isinstance(tool_input, dict):
        return False
    agent_type = tool_input.get("agent_type")
    task_name = tool_input.get("task_name")
    return any(
        isinstance(value, str) and "review" in value.casefold()
        for value in (agent_type, task_name)
    )


def structured_target(response: object) -> Optional[str]:
    if not isinstance(response, dict) or explicit_error(response):
        return None
    target = response.get("task_name")
    if not isinstance(target, str) or not target.startswith("/root/"):
        return None
    return target


def expected_instruction(state: dict[str, Any]) -> str:
    target = state.get("target")
    expected = state.get("expected")
    if expected in {"followup", "followup_inflight"}:
        return (
            "Call collaboration.followup_task directly with target="
            f"{target}; do not route it through functions.*."
        )
    if expected in {"wait", "verdict"}:
        return (
            "Call collaboration.wait_agent directly and wait for the active reviewer; "
            "do not use functions.wait."
        )
    return "The active reviewer collaboration lifecycle is unresolved."


def handle_spawn_post(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    if payload.get("tool_name") not in SPAWN_TOOLS or not reviewer_request(
        payload.get("tool_input")
    ):
        return
    target = structured_target(payload.get("tool_response"))
    if target is None:
        block(
            "Reviewer spawn_agent did not return a structured canonical target; "
            "the review lifecycle was not bound.",
            "PostToolUse",
        )
        return
    if state.get("target") and state.get("expected") not in {None, "approved"}:
        state["expected"] = "uncertain"
        state["uncertainty_reason"] = "a second reviewer was spawned before completion"
        save_state(path, state)
        block(
            "Reviewer spawn_agent was not accepted because another reviewer lifecycle "
            "is still active.",
            "PostToolUse",
        )
        return
    tool_input = payload.get("tool_input")
    assert isinstance(tool_input, dict)
    state = {
        "target": target,
        "agent_type": tool_input.get("agent_type"),
        "expected": "wait",
    }
    tool_response = payload.get("tool_response")
    if isinstance(tool_response, dict) and isinstance(
        tool_response.get("agent_id"), str
    ):
        state["agent_id"] = tool_response["agent_id"]
    save_state(path, state)


def handle_followup_pre(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    target = state.get("target")
    if not isinstance(target, str):
        deny(
            "collaboration.followup_task requires a target bound from a successful "
            "spawn_agent structured result."
        )
        return
    if payload.get("tool_name") not in FOLLOWUP_TOOLS:
        deny(expected_instruction(state))
        return
    if state.get("expected") != "followup":
        deny(expected_instruction(state))
        return
    tool_input = payload.get("tool_input")
    tool_use_id = payload.get("tool_use_id")
    candidate_target = tool_input.get("target") if isinstance(tool_input, dict) else None
    if candidate_target != target or not isinstance(tool_use_id, str) or not tool_use_id:
        deny(
            "collaboration.followup_task must use the bound reviewer target "
            f"{target} and a structured tool_use_id."
        )
        return
    state["expected"] = "followup_inflight"
    state["pending_followup"] = {
        "tool_use_id": tool_use_id,
        "target": candidate_target,
    }
    save_state(path, state)


def reject_followup_result(path: Path, state: dict[str, Any]) -> None:
    state["expected"] = "uncertain"
    state["uncertainty_reason"] = "followup_task result could not be correlated"
    save_state(path, state)
    block(
        "The followup_task result was not accepted because its tool_use_id, original "
        "target, or explicit success status could not be correlated. Do not issue "
        "another followup_task automatically.",
        "PostToolUse",
    )


def handle_followup_post(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    pending = state.get("pending_followup")
    tool_input = payload.get("tool_input")
    if (
        payload.get("tool_name") not in FOLLOWUP_TOOLS
        or state.get("expected") != "followup_inflight"
        or not isinstance(pending, dict)
        or payload.get("tool_use_id") != pending.get("tool_use_id")
        or not isinstance(tool_input, dict)
        or tool_input.get("target") != pending.get("target")
        or explicit_error(payload.get("tool_response"))
    ):
        reject_followup_result(path, state)
        return
    state["expected"] = "wait"
    state.pop("pending_followup", None)
    state.pop("pending_wait", None)
    state.pop("wait_confirmed", None)
    state.pop("uncertainty_reason", None)
    save_state(path, state)


def handle_wait_pre(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    if not state.get("target"):
        return
    if payload.get("tool_name") not in WAIT_TOOLS:
        deny(expected_instruction(state))
        return
    if state.get("expected") not in {"wait", "verdict"}:
        reason = state.get("uncertainty_reason")
        if reason:
            deny(f"The reviewer lifecycle is uncertain: {reason}.")
        else:
            deny(expected_instruction(state))
        return
    tool_use_id = payload.get("tool_use_id")
    if not isinstance(tool_use_id, str) or not tool_use_id:
        deny("collaboration.wait_agent requires a structured tool_use_id.")
        return
    state["expected"] = "verdict"
    state["wait_confirmed"] = False
    state["pending_wait"] = {"tool_use_id": tool_use_id}
    save_state(path, state)


def apply_pending_verdict(state: dict[str, Any]) -> None:
    verdict = state.pop("pending_verdict", None)
    state.pop("pending_followup", None)
    state.pop("pending_wait", None)
    state.pop("wait_confirmed", None)
    state.pop("uncertainty_reason", None)
    if verdict == "CHANGES_REQUESTED":
        state["expected"] = "followup"
    elif verdict == "APPROVED":
        state["expected"] = "approved"
    elif verdict == "BLOCKED":
        state["expected"] = "blocked"


def handle_wait_post(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    pending = state.get("pending_wait")
    if state.get("expected") != "verdict" or not isinstance(pending, dict):
        return
    if payload.get("tool_use_id") != pending.get("tool_use_id"):
        state["expected"] = "uncertain"
        state["uncertainty_reason"] = "wait_agent result could not be correlated"
        save_state(path, state)
        block("The wait_agent result was not accepted.", "PostToolUse")
        return
    if explicit_error(payload.get("tool_response")):
        state["expected"] = "wait"
        state.pop("pending_wait", None)
        state.pop("wait_confirmed", None)
        save_state(path, state)
        block(
            "collaboration.wait_agent failed explicitly; call it directly again.",
            "PostToolUse",
        )
        return
    state["wait_confirmed"] = True
    state.pop("pending_wait", None)
    if state.get("pending_verdict"):
        apply_pending_verdict(state)
    save_state(path, state)


def handle_subagent_stop(
    payload: dict[str, Any], path: Path, state: dict[str, Any]
) -> None:
    if not state.get("target"):
        return
    lifecycle_stage = state.get("expected")
    if lifecycle_stage not in {"wait", "verdict", "followup_inflight"}:
        return
    expected_agent_type = state.get("agent_type")
    actual_agent_type = payload.get("agent_type")
    if expected_agent_type and actual_agent_type != expected_agent_type:
        return
    expected_agent_id = state.get("agent_id")
    actual_agent_id = payload.get("agent_id")
    if expected_agent_id and actual_agent_id != expected_agent_id:
        return
    message = payload.get("last_assistant_message")
    verdicts = set(VERDICT_PATTERN.findall(message if isinstance(message, str) else ""))
    if len(verdicts) != 1:
        state["expected"] = "uncertain"
        state["uncertainty_reason"] = "reviewer stopped without one explicit verdict"
    else:
        state["pending_verdict"] = verdicts.pop()
        if lifecycle_stage == "verdict" and state.get("wait_confirmed") is True:
            apply_pending_verdict(state)
    save_state(path, state)


def handle_stop(state: dict[str, Any]) -> None:
    if state.get("expected") in {"followup", "followup_inflight", "wait", "verdict"}:
        block(expected_instruction(state), "Stop")


def handle_pre(payload: dict[str, Any], path: Path, state: dict[str, Any]) -> None:
    tool_name = payload.get("tool_name")
    if tool_name in FOLLOWUP_TOOLS | WRONG_FOLLOWUP_TOOLS:
        handle_followup_pre(payload, path, state)
        return
    if tool_name in WAIT_TOOLS | WRONG_WAIT_TOOLS:
        handle_wait_pre(payload, path, state)
        return
    if tool_name in EXEC_TOOLS and state.get("expected") in {
        "followup",
        "followup_inflight",
        "wait",
        "verdict",
    }:
        serialized_input = json.dumps(payload.get("tool_input"), ensure_ascii=False)
        if any(
            token in serialized_input
            for token in ("followup_task", "wait_agent", "functions.wait")
        ):
            deny(expected_instruction(state))


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return 0
    if not isinstance(payload, dict):
        return 0
    session_id = payload.get("session_id")
    event = payload.get("hook_event_name")
    if not isinstance(session_id, str) or not session_id or not isinstance(event, str):
        return 0
    path = state_path(session_id)
    if event == "SessionEnd":
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        return 0
    state = load_state(path)
    if event == "PreToolUse":
        handle_pre(payload, path, state)
    elif event == "PostToolUse":
        tool_name = payload.get("tool_name")
        if tool_name in SPAWN_TOOLS:
            handle_spawn_post(payload, path, state)
        elif tool_name in FOLLOWUP_TOOLS:
            handle_followup_post(payload, path, state)
        elif tool_name in WAIT_TOOLS:
            handle_wait_post(payload, path, state)
    elif event == "SubagentStop":
        handle_subagent_stop(payload, path, state)
    elif event == "Stop":
        handle_stop(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
