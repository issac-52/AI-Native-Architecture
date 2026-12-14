import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import agent_discovery_trial as agent


class AgentRecorderTests(unittest.TestCase):
    def test_gold_exists_and_paths_are_relative(self):
        for profile in agent.GOLD:
            for file in agent.GOLD[profile]:
                self.assertTrue((agent.ROOT / file).is_file(), (profile, file))
                self.assertEqual(agent.normalize_paths(["./" + file]), {file})

    def test_scoring_exact_and_partial(self):
        selected = agent.GOLD["layered"]
        self.assertEqual(agent.score(selected, selected)["f1"], 1)
        self.assertEqual(agent.score(selected[:1], selected)["recall"], 0.5)
        self.assertEqual(agent.score([], selected)["all_loci_found"], 0)

    def test_token_usage_and_unique_tool_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            trace = Path(folder) / "trace.jsonl"
            events = [
                {"type": "turn.started"},
                {"type": "item.started", "item": {"id": "1", "type": "command_execution"}},
                {"type": "item.completed", "item": {"id": "1", "type": "command_execution"}},
                {"type": "turn.completed", "usage": {
                    "input_tokens": 100, "cached_input_tokens": 25, "output_tokens": 40
                }},
            ]
            trace.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            parsed = agent.parse_codex_events(trace)
            self.assertTrue(parsed["turn_completed"])
            self.assertEqual(parsed["tool_calls"], 1)
            self.assertEqual(parsed["input_tokens"], 100)
            self.assertEqual(parsed["output_tokens"], 40)

    def test_dry_run_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = agent.build_fixture("ai_native", folder)
            self.assertTrue((repo / agent.GOLD["ai_native"][0]).is_file())
            self.assertTrue((repo / agent.GOLD["ai_native"][1]).is_file())
            self.assertTrue((repo / ".git").is_dir())

    def test_claude_fixture_uses_claude_rules_file(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = agent.build_fixture("layered", folder, agent="claude")
            self.assertTrue((repo / "CLAUDE.md").is_file())
            self.assertFalse((repo / "AGENTS.md").exists())
            self.assertEqual((repo / "CLAUDE.md").read_text(encoding="utf-8"),
                             agent.COMMON_AGENT_RULES)

    def _claude_trace(self, folder, events):
        trace = Path(folder) / "claude.jsonl"
        trace.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
        return agent.parse_claude_events(trace)

    def test_claude_usage_tools_and_structured_output(self):
        files = {"files": agent.GOLD["layered"]}
        events = [
            {"type": "active_goal", "value": None},
            {"type": "system", "subtype": "init", "model": "claude-test-1",
             "tools": ["Glob", "Grep", "Read", "StructuredOutput"]},
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "looking"},
                {"type": "tool_use", "id": "t1", "name": "Grep", "input": {}}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "t1", "name": "Grep", "input": {}},
                {"type": "tool_use", "id": "t2", "name": "Read", "input": {}}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "t3", "name": "StructuredOutput",
                 "input": files}]}},
            {"type": "result", "subtype": "success", "is_error": False,
             "structured_output": files, "total_cost_usd": 0.01, "num_turns": 4,
             "usage": {"input_tokens": 10, "cache_creation_input_tokens": 200,
                       "cache_read_input_tokens": 300, "output_tokens": 50}},
        ]
        with tempfile.TemporaryDirectory() as folder:
            parsed = self._claude_trace(folder, events)
        self.assertTrue(parsed["turn_completed"])
        self.assertEqual(parsed["tool_calls"], 2)
        self.assertEqual(parsed["input_tokens"], 510)
        self.assertEqual(parsed["cached_input_tokens"], 300)
        self.assertEqual(parsed["cache_creation_input_tokens"], 200)
        self.assertEqual(parsed["output_tokens"], 50)
        self.assertEqual(parsed["answer"], files)
        self.assertEqual(parsed["resolved_model"], "claude-test-1")

    def test_claude_answer_fallbacks(self):
        files = {"files": ["a/B.java"]}
        with tempfile.TemporaryDirectory() as folder:
            via_tool = self._claude_trace(folder, [
                {"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "id": "x", "name": "StructuredOutput",
                     "input": files}]}},
                {"type": "result", "subtype": "success", "is_error": False,
                 "result": "done", "usage": {}}])
            via_text = self._claude_trace(folder, [
                {"type": "result", "subtype": "success", "is_error": False,
                 "result": json.dumps(files), "usage": {}}])
        self.assertEqual(via_tool["answer"], files)
        self.assertEqual(via_text["answer"], files)

    def test_claude_error_result_is_not_completed(self):
        # Shape observed from an unauthenticated CLI: subtype "success" but is_error.
        with tempfile.TemporaryDirectory() as folder:
            parsed = self._claude_trace(folder, [
                {"type": "result", "subtype": "success", "is_error": True,
                 "result": "Authentication error", "usage": {"input_tokens": 0}}])
        self.assertFalse(parsed["turn_completed"])
        self.assertIsNone(parsed["answer"])

    def test_claude_command_exposes_only_read_tools(self):
        import argparse
        args = argparse.Namespace(agent="claude", agent_bin="claude", model="m")
        command = agent.agent_command(args, Path("schema.json"), Path("final.json"))
        self.assertEqual(command[command.index("--tools") + 1], "Read,Glob,Grep")
        self.assertNotIn("--dangerously-skip-permissions", command)
        self.assertEqual(command[-1], agent.PROMPT)
        codex = agent.agent_command(
            argparse.Namespace(agent="codex", agent_bin="codex", model="m"),
            Path("schema.json"), Path("final.json"))
        self.assertEqual(codex[:6], ["codex", "exec", "--ephemeral", "--json",
                                     "--sandbox", "read-only"])

    def test_adjudicated_score_accepts_documented_alternative_only(self):
        backend, form = agent.GOLD["fsd_frontend"]
        api = "variants/fsd-web/src/shared/api/orders.js"
        self.assertEqual(agent.score([backend, api], [backend, form])["recall"], 0.5)
        adjudicated = agent.score_adjudicated([backend, api], "fsd_frontend")
        self.assertEqual(adjudicated["recall_adjudicated"], 1.0)
        self.assertEqual(adjudicated["precision_adjudicated"], 1.0)
        wrong = agent.score_adjudicated([backend, "variants/fsd-web/src/app/main.jsx"],
                                        "fsd_frontend")
        self.assertEqual(wrong["recall_adjudicated"], 0.5)
        self.assertEqual(wrong["precision_adjudicated"], 0.5)
        same = agent.score_adjudicated(agent.GOLD["layered"], "layered")
        self.assertEqual(same["recall_adjudicated"], 1.0)
        for profile, mapping in agent.GOLD_ALTERNATIVES.items():
            for gold, alternatives in mapping.items():
                self.assertIn(gold, agent.GOLD[profile])
                for path in alternatives:
                    self.assertTrue((agent.ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
