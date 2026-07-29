import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "hooks" / "collaboration_guard.py"
TARGET = "/root/reviewer_fixture"


class CollaborationGuardTests(unittest.TestCase):
    def run_hook(
        self, payload: dict, state_directory: Path
    ) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment["DW_COLLABORATION_GUARD_STATE_DIR"] = str(state_directory)
        return subprocess.run(
            [sys.executable, str(GUARD)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=False,
            env=environment,
        )

    def payload(self, event: str, **fields: object) -> dict:
        return {
            "session_id": "session-fixture",
            "hook_event_name": event,
            **fields,
        }

    def write_transcript(self, path: Path, items: list[object]) -> None:
        path.write_text(
            "".join(json.dumps(item) + "\n" for item in items),
            encoding="utf-8",
        )

    def transcript_item(self, payload: dict, turn_id: str = "turn-fixture") -> dict:
        payload = dict(payload)
        payload["internal_chat_message_metadata_passthrough"] = {
            "turn_id": turn_id
        }
        return {"type": "response_item", "payload": payload}

    def transcript_call(
        self, name: str, call_id: str, arguments: dict, turn_id: str = "turn-fixture"
    ) -> dict:
        return self.transcript_item(
            {
                "type": "function_call",
                "name": name,
                "call_id": call_id,
                "arguments": json.dumps(arguments),
            },
            turn_id,
        )

    def transcript_output(
        self, call_id: str, output: object, turn_id: str = "turn-fixture"
    ) -> dict:
        return self.transcript_item(
            {
                "type": "function_call_output",
                "call_id": call_id,
                "output": json.dumps(output),
            },
            turn_id,
        )

    def transcript_verdict(
        self, target: str, verdict: str, turn_id: str = "turn-fixture"
    ) -> dict:
        return self.transcript_item(
            {
                "type": "agent_message",
                "author": target,
                "recipient": "/root",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            "Message Type: FINAL_ANSWER\n"
                            "Task name: /root\n"
                            f"Sender: {target}\n"
                            f"Payload:\n{verdict}"
                        ),
                    }
                ],
            },
            turn_id,
        )

    def transcript_spawn(self, call_id: str = "spawn-call") -> list[dict]:
        return [
            self.transcript_call(
                "spawn_agent",
                call_id,
                {"task_name": "reviewer_fixture", "agent_type": "reviewer"},
            ),
            self.transcript_output(call_id, {"task_name": TARGET}),
        ]

    def transcript_wait(self, call_id: str = "wait-call") -> list[dict]:
        return [
            self.transcript_call("wait_agent", call_id, {"timeout_ms": 120000}),
            self.transcript_output(
                call_id, {"message": "Wait completed.", "timed_out": False}
            ),
        ]

    def bind_reviewer(self, state_directory: Path) -> None:
        completed = self.run_hook(
            self.payload(
                "PostToolUse",
                tool_name="spawn_agent",
                tool_use_id="spawn-call",
                tool_input={
                    "task_name": "reviewer_fixture",
                    "agent_type": "reviewer",
                },
                tool_response={"task_name": TARGET},
            ),
            state_directory,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def require_followup(self, state_directory: Path) -> None:
        self.allow_wait(state_directory, "initial-wait")
        completed_wait = self.complete_wait(state_directory, "initial-wait")
        self.assertEqual(0, completed_wait.returncode, completed_wait.stderr)
        completed = self.run_hook(
            self.payload(
                "SubagentStop",
                agent_id="agent-fixture",
                agent_type="reviewer",
                last_assistant_message="Verdict: CHANGES_REQUESTED",
                stop_hook_active=False,
            ),
            state_directory,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def allow_wait(self, state_directory: Path, tool_use_id: str) -> None:
        completed = self.run_hook(
            self.payload(
                "PreToolUse",
                tool_name="wait_agent",
                tool_use_id=tool_use_id,
                tool_input={"timeout_ms": 120000},
            ),
            state_directory,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def complete_wait(
        self, state_directory: Path, tool_use_id: str, response: object = None
    ) -> subprocess.CompletedProcess[str]:
        return self.run_hook(
            self.payload(
                "PostToolUse",
                tool_name="wait_agent",
                tool_use_id=tool_use_id,
                tool_input={"timeout_ms": 120000},
                tool_response=response,
            ),
            state_directory,
        )

    def allow_followup(self, state_directory: Path) -> None:
        completed = self.run_hook(
            self.payload(
                "PreToolUse",
                tool_name="followup_task",
                tool_use_id="followup-call",
                tool_input={"target": TARGET, "message": "Review the correction."},
            ),
            state_directory,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def complete_followup(
        self, state_directory: Path, response: object = None
    ) -> subprocess.CompletedProcess[str]:
        return self.run_hook(
            self.payload(
                "PostToolUse",
                tool_name="followup_task",
                tool_use_id="followup-call",
                tool_input={"target": TARGET, "message": "Review the correction."},
                tool_response=response,
            ),
            state_directory,
        )

    def test_matching_direct_followup_is_allowed_for_the_bound_reviewer(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)

            completed = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="followup_task",
                    tool_use_id="followup-call",
                    tool_input={"target": TARGET, "message": "Review the correction."},
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def test_wrong_namespace_or_target_is_denied_before_followup(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)

            for tool_name, target in (
                ("functions.followup_task", TARGET),
                ("followup_task", "/root/different_fixture"),
            ):
                with self.subTest(tool_name=tool_name, target=target):
                    completed = self.run_hook(
                        self.payload(
                            "PreToolUse",
                            tool_name=tool_name,
                            tool_use_id="followup-call",
                            tool_input={"target": target, "message": "Review again."},
                        ),
                        state_directory,
                    )
                    self.assertEqual(0, completed.returncode, completed.stderr)
                    output = json.loads(completed.stdout)
                    decision = output["hookSpecificOutput"]
                    self.assertEqual("PreToolUse", decision["hookEventName"])
                    self.assertEqual("deny", decision["permissionDecision"])
                    self.assertIn(TARGET, decision["permissionDecisionReason"])

    def test_followup_without_a_structured_spawn_binding_is_denied(self):
        with tempfile.TemporaryDirectory() as directory:
            completed = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="followup_task",
                    tool_use_id="followup-call",
                    tool_input={"target": TARGET, "message": "Review again."},
                ),
                Path(directory),
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        output = json.loads(completed.stdout)
        self.assertEqual(
            "deny", output["hookSpecificOutput"]["permissionDecision"]
        )
        self.assertIn("successful spawn_agent", completed.stdout)

    def test_post_followup_accepts_empty_success_for_the_same_tool_use_and_target(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)
            self.allow_followup(state_directory)

            accepted = self.complete_followup(state_directory)

        self.assertEqual(0, accepted.returncode, accepted.stderr)
        self.assertEqual("", accepted.stdout)

    def test_post_followup_rejects_mismatched_call_or_explicit_error(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)
            self.allow_followup(state_directory)

            mismatched = self.run_hook(
                self.payload(
                    "PostToolUse",
                    tool_name="followup_task",
                    tool_use_id="different-call",
                    tool_input={"target": TARGET, "message": "Review again."},
                    tool_response=None,
                ),
                state_directory,
            )
            explicit_error = self.complete_followup(
                state_directory,
                {"isError": True, "message": "target not found"},
            )

        for completed in (mismatched, explicit_error):
            with self.subTest(output=completed.stdout):
                self.assertEqual(0, completed.returncode, completed.stderr)
                output = json.loads(completed.stdout)
                self.assertEqual("block", output["decision"])
                self.assertIn("not accepted", output["reason"])

    def test_functions_wait_is_denied_until_direct_wait_agent_is_used(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)
            self.allow_followup(state_directory)
            accepted = self.complete_followup(state_directory)
            self.assertEqual(0, accepted.returncode, accepted.stderr)

            wrong_wait = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="wait",
                    tool_use_id="wrong-wait",
                    tool_input={"cell_id": "not-a-reviewer"},
                ),
                state_directory,
            )
            correct_wait = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="wait_agent",
                    tool_use_id="reviewer-wait",
                    tool_input={"timeout_ms": 120000},
                ),
                state_directory,
            )

        output = json.loads(wrong_wait.stdout)
        self.assertEqual("deny", output["hookSpecificOutput"]["permissionDecision"])
        self.assertIn("collaboration.wait_agent", completed_text(wrong_wait))
        self.assertEqual(0, correct_wait.returncode, correct_wait.stderr)
        self.assertEqual("", correct_wait.stdout)

    def test_stop_requires_the_missing_direct_followup_and_wait_actions(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)

            before_followup = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Blocked."
                ),
                state_directory,
            )
            followup_stop = json.loads(before_followup.stdout)
            self.assertEqual("block", followup_stop["decision"])
            self.assertIn("collaboration.followup_task", followup_stop["reason"])
            self.assertIn(TARGET, followup_stop["reason"])

            self.allow_followup(state_directory)
            accepted = self.complete_followup(state_directory)
            self.assertEqual(0, accepted.returncode, accepted.stderr)
            before_wait = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )
            wait_stop = json.loads(before_wait.stdout)
            self.assertEqual("block", wait_stop["decision"])
            self.assertIn("collaboration.wait_agent", wait_stop["reason"])

            approved = self.run_hook(
                self.payload(
                    "SubagentStop",
                    agent_id="agent-fixture",
                    agent_type="reviewer",
                    last_assistant_message="Verdict: APPROVED",
                    stop_hook_active=False,
                ),
                state_directory,
            )
            self.assertEqual(0, approved.returncode, approved.stderr)
            still_before_wait = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )
            self.assertIn(
                "collaboration.wait_agent",
                json.loads(still_before_wait.stdout)["reason"],
            )
            self.allow_wait(state_directory, "followup-wait")
            completed_wait = self.complete_wait(state_directory, "followup-wait")
            self.assertEqual(0, completed_wait.returncode, completed_wait.stderr)
            after_approval = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )

        self.assertEqual(0, after_approval.returncode, after_approval.stderr)
        self.assertEqual("", after_approval.stdout)

    def test_verdict_before_initial_wait_is_consumed_only_after_correlated_wait(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            early_verdict = self.run_hook(
                self.payload(
                    "SubagentStop",
                    agent_id="agent-fixture",
                    agent_type="reviewer",
                    last_assistant_message="Verdict: APPROVED",
                    stop_hook_active=False,
                ),
                state_directory,
            )
            self.assertEqual(0, early_verdict.returncode, early_verdict.stderr)
            before_wait = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )
            self.assertIn(
                "collaboration.wait_agent", json.loads(before_wait.stdout)["reason"]
            )

            self.allow_wait(state_directory, "initial-wait")
            completed_wait = self.complete_wait(state_directory, "initial-wait")
            self.assertEqual(0, completed_wait.returncode, completed_wait.stderr)
            after_wait = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )

        self.assertEqual("", after_wait.stdout)

    def test_approved_verdict_is_preserved_when_correlated_wait_times_out(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            approved = self.run_hook(
                self.payload(
                    "SubagentStop",
                    agent_id="agent-fixture",
                    agent_type="reviewer",
                    last_assistant_message="Verdict: APPROVED",
                    stop_hook_active=False,
                ),
                state_directory,
            )
            self.assertEqual(0, approved.returncode, approved.stderr)

            self.allow_wait(state_directory, "timed-out-wait")
            completed_wait = self.complete_wait(
                state_directory,
                "timed-out-wait",
                {"message": "Wait timed out.", "timed_out": True},
            )
            self.assertEqual(0, completed_wait.returncode, completed_wait.stderr)
            after_timeout = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )

        self.assertEqual(0, after_timeout.returncode, after_timeout.stderr)
        self.assertEqual("", after_timeout.stdout)

    def test_initial_wait_before_verdict_requires_both_correlated_events(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.allow_wait(state_directory, "initial-wait")
            completed_wait = self.complete_wait(state_directory, "initial-wait")
            self.assertEqual(0, completed_wait.returncode, completed_wait.stderr)
            before_verdict = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )
            self.assertIn(
                "collaboration.wait_agent", json.loads(before_verdict.stdout)["reason"]
            )
            verdict = self.run_hook(
                self.payload(
                    "SubagentStop",
                    agent_id="agent-fixture",
                    agent_type="reviewer",
                    last_assistant_message="Verdict: APPROVED",
                    stop_hook_active=False,
                ),
                state_directory,
            )
            self.assertEqual(0, verdict.returncode, verdict.stderr)
            after_verdict = self.run_hook(
                self.payload(
                    "Stop", stop_hook_active=False, last_assistant_message="Done."
                ),
                state_directory,
            )

        self.assertEqual("", after_verdict.stdout)

    def test_second_reviewer_uncertainty_cannot_reassign_a_verdict(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            second_spawn = self.run_hook(
                self.payload(
                    "PostToolUse",
                    tool_name="spawn_agent",
                    tool_use_id="second-spawn",
                    tool_input={
                        "task_name": "second_reviewer_fixture",
                        "agent_type": "reviewer",
                    },
                    tool_response={"task_name": "/root/second_reviewer_fixture"},
                ),
                state_directory,
            )
            self.assertEqual(
                "block", json.loads(second_spawn.stdout)["decision"]
            )
            stray_verdict = self.run_hook(
                self.payload(
                    "SubagentStop",
                    agent_id="second-agent",
                    agent_type="reviewer",
                    last_assistant_message="Verdict: CHANGES_REQUESTED",
                    stop_hook_active=False,
                ),
                state_directory,
            )
            self.assertEqual(0, stray_verdict.returncode, stray_verdict.stderr)
            blocked_followup = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="followup_task",
                    tool_use_id="followup-call",
                    tool_input={"target": TARGET, "message": "Review again."},
                ),
                state_directory,
            )

        output = json.loads(blocked_followup.stdout)
        self.assertEqual("deny", output["hookSpecificOutput"]["permissionDecision"])
        self.assertIn("unresolved", completed_text(blocked_followup))

    def test_uncertain_followup_result_blocks_wait_without_requesting_a_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            self.bind_reviewer(state_directory)
            self.require_followup(state_directory)
            self.allow_followup(state_directory)
            rejected = self.complete_followup(
                state_directory,
                {"isError": True, "message": "target not found"},
            )
            self.assertEqual(0, rejected.returncode, rejected.stderr)

            blocked_wait = self.run_hook(
                self.payload(
                    "PreToolUse",
                    tool_name="wait_agent",
                    tool_use_id="reviewer-wait",
                    tool_input={"timeout_ms": 120000},
                ),
                state_directory,
            )

        blocked_output = json.loads(blocked_wait.stdout)
        self.assertEqual(
            "deny", blocked_output["hookSpecificOutput"]["permissionDecision"]
        )
        self.assertIn("uncertain", completed_text(blocked_wait))
        self.assertNotIn("retry", completed_text(blocked_wait).casefold())

    def test_session_end_removes_only_its_guard_state(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory)
            unrelated = state_directory / "unrelated.txt"
            unrelated.write_text("preserve\n", encoding="utf-8")
            self.bind_reviewer(state_directory)
            self.assertGreater(len(list(state_directory.iterdir())), 1)

            completed = self.run_hook(
                self.payload("SessionEnd", reason="other"), state_directory
            )

            self.assertEqual(0, completed.returncode, completed.stderr)
            self.assertEqual("", completed.stdout)
            self.assertEqual("preserve\n", unrelated.read_text(encoding="utf-8"))
            self.assertEqual([unrelated], list(state_directory.iterdir()))

    def test_stop_accepts_a_complete_reviewer_lifecycle_recovered_from_transcript(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait(),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def test_stop_blocks_transcript_reviewer_verdict_without_direct_wait(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("collaboration.wait_agent", output["reason"])

    def test_stop_requires_transcript_followup_after_changes_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait(),
                    self.transcript_verdict(TARGET, "CHANGES_REQUESTED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("collaboration.followup_task", output["reason"])
        self.assertIn(TARGET, output["reason"])

    def test_stop_accepts_transcript_followup_wait_and_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait("initial-wait"),
                    self.transcript_verdict(TARGET, "CHANGES_REQUESTED"),
                    self.transcript_call(
                        "followup_task",
                        "followup-call",
                        {"target": TARGET, "message": "Review the correction."},
                    ),
                    self.transcript_output("followup-call", {}),
                    *self.transcript_wait("followup-wait"),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def test_stop_blocks_transcript_followup_before_changes_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait(),
                    self.transcript_call(
                        "followup_task",
                        "early-followup",
                        {"target": TARGET, "message": "Review again."},
                    ),
                    self.transcript_output("early-followup", {}),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("unexpected", output["reason"])

    def test_stop_keeps_failed_transcript_followup_uncertain_after_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait("initial-wait"),
                    self.transcript_verdict(TARGET, "CHANGES_REQUESTED"),
                    self.transcript_call(
                        "followup_task",
                        "failed-followup",
                        {"target": TARGET, "message": "Review the correction."},
                    ),
                    self.transcript_output("failed-followup", {"isError": True}),
                    self.transcript_call(
                        "followup_task",
                        "retried-followup",
                        {"target": TARGET, "message": "Retry review."},
                    ),
                    self.transcript_output("retried-followup", {}),
                    *self.transcript_wait("followup-wait"),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("failed explicitly", output["reason"])

    def test_stop_rejects_wrong_namespace_transcript_followup(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait("initial-wait"),
                    self.transcript_verdict(TARGET, "CHANGES_REQUESTED"),
                    self.transcript_call(
                        "functions.followup_task",
                        "wrong-followup",
                        {"target": TARGET, "message": "Review the correction."},
                    ),
                    self.transcript_output("wrong-followup", {}),
                    *self.transcript_wait("followup-wait"),
                    self.transcript_verdict(TARGET, "APPROVED"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("direct collaboration.followup_task", output["reason"])

    def test_stop_accepts_verdict_before_transcript_followup_result(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *self.transcript_spawn(),
                    *self.transcript_wait("initial-wait"),
                    self.transcript_verdict(TARGET, "CHANGES_REQUESTED"),
                    self.transcript_call(
                        "followup_task",
                        "followup-call",
                        {"target": TARGET, "message": "Review the correction."},
                    ),
                    self.transcript_verdict(TARGET, "APPROVED"),
                    self.transcript_output("followup-call", {}),
                    *self.transcript_wait("followup-wait"),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def test_stop_ignores_reviewer_lifecycle_from_a_different_turn(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(
                transcript,
                [
                    *[
                        self.transcript_item(item["payload"], "previous-turn")
                        for item in self.transcript_spawn()
                    ],
                    self.transcript_verdict(
                        TARGET, "CHANGES_REQUESTED", "previous-turn"
                    ),
                ],
            )

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)

    def test_stop_fails_closed_on_non_object_transcript_record_after_reviewer_spawn(self):
        with tempfile.TemporaryDirectory() as directory:
            state_directory = Path(directory) / "state"
            transcript = Path(directory) / "rollout.jsonl"
            self.write_transcript(transcript, [*self.transcript_spawn(), []])

            completed = self.run_hook(
                self.payload(
                    "Stop",
                    turn_id="turn-fixture",
                    transcript_path=str(transcript),
                    stop_hook_active=False,
                    last_assistant_message="Done.",
                ),
                state_directory,
            )

        self.assertEqual(0, completed.returncode, completed.stderr)
        output = json.loads(completed.stdout)
        self.assertEqual("block", output["decision"])
        self.assertIn("malformed JSONL", output["reason"])


def completed_text(completed: subprocess.CompletedProcess[str]) -> str:
    return completed.stdout + completed.stderr


if __name__ == "__main__":
    unittest.main()
