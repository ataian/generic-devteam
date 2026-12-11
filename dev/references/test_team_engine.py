"""Offline team engine and companion contract checks."""
from contextlib import ExitStack
import json
import os
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "references"))
try:
    from team_engine import Engine, launcher_snapshot
except ModuleNotFoundError as error:
    if error.name != "team_engine":
        raise
    Engine = launcher_snapshot = None


class CompanionContractTests(unittest.TestCase):

    def test_ships_engine_helper(self):
        files = json.loads((ROOT / "manifest.json").read_text())["files"]
        self.assertIn("references/team_engine.py", files)
        self.assertTrue((ROOT / "references/team_engine.py").is_file())


    def test_absent_unit_readback_requests_empty_properties(self):
        target = object.__new__(Engine)
        target.unit = "docker-sample.service"
        fields = {"LoadState": "not-found", "ActiveState": "inactive", "FragmentPath": "",
                  "DropInPaths": "", "ControlGroup": "", "UnitFileState": "", "NeedDaemonReload": "no"}

        def show(*args):
            return "\n".join(f"{key}={value}" for key, value in fields.items() if value or "--all" in args)

        with patch.object(target, "systemctl", side_effect=show):
            self.assertEqual(target.service(), fields)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(Engine, "team_engine helper absent")
        stack = ExitStack()
        self.addCleanup(stack.close)
        # Engine socket limits require this fixture root to stay short even when TMPDIR is inherited.
        self.base = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="team-engine-", dir="/tmp")))
        self.assertEqual(self.base.parent, Path("/tmp"))
        self.runtime = self.base / "run"
        self.runtime.mkdir(mode=0o700)
        stack.enter_context(patch.dict(os.environ, {
            "XDG_RUNTIME_DIR": str(self.runtime),
            "XDG_CONFIG_HOME": str(self.base / "config"),
            "XDG_DATA_HOME": str(self.base / "data"),
        }, clear=True))
        stack.enter_context(patch("team_engine.Path.home", return_value=self.base))
        self.target = Engine("sample", private_network=True)
        executable = self.base / "fixture-tool"
        executable.write_text("fixture tool")
        tools = {name: executable for name in ("dockerd", "dockerd-rootless.sh", "rootlesskit")}
        stack.enter_context(patch.object(self.target, "service_tools", return_value=tools))
        self.runtime_tool = executable
        self.service = {"LoadState": "not-found", "ActiveState": "inactive"}
        self.contexts = {}
        self.builder_name = "devteam-sample"
        self.daemon_id = "sample-daemon"
        self.writes = []
        stack.enter_context(patch.object(self.target, "service", side_effect=lambda: dict(self.service)))
        stack.enter_context(patch.object(self.target, "context_endpoint", side_effect=self.contexts.get))
        stack.enter_context(patch.object(self.target, "daemon", side_effect=self.daemon))
        stack.enter_context(patch.object(self.target, "verify_builder"))
        stack.enter_context(patch.object(self.target, "prerequisites"))
        stack.enter_context(patch.object(self.target, "linger", return_value="unknown"))
        stack.enter_context(patch.object(self.target, "cli_defaults", return_value={"context": "previous"}))
        stack.enter_context(patch.object(self.target, "cli_tools", return_value={"docker": "fixture"}))
        stack.enter_context(patch.object(self.target, "command", side_effect=self.command))

    def daemon(self, service):
        self.assertEqual(service["ActiveState"], "active")
        return self.daemon_id

    def command(self, *args):
        self.writes.append(args)
        if "daemon-reload" in args:
            self.service.update(LoadState="loaded", FragmentPath=str(self.target.unit_file))
        if "enable" in args:
            self.service["UnitFileState"] = "enabled"
        if "start" in args:
            self.service["ActiveState"] = "active"
            self.target.socket.parent.mkdir(mode=0o700)
            self.target.data_root.mkdir(mode=0o700, parents=True)
        if args[:3] == ("docker", "context", "create"):
            self.contexts[args[3]] = self.target.endpoint
        return ""

    def test_create_and_explicit_reuse_preserve_existing_defaults(self):
        plan = self.target.propose()
        self.assertEqual(plan["action"], "create", plan)
        self.assertEqual(self.writes, [])
        self.assertIn("DOCKERD_ROOTLESS_ROOTLESSKIT_PORT_DRIVER=none", plan["unit_text"])
        self.assertIn(f'DOCKERD={self.runtime_tool}', plan["unit_text"])
        self.assertNotIn("tcp://", plan["unit_text"])
        observed = self.target.apply(plan)
        self.assertEqual(observed["engine"], {
            "context": "devteam-sample", "endpoint": self.target.endpoint,
            "daemon_id": "sample-daemon", "rootless": True, "builder": "devteam-sample",
        })
        self.assertEqual(observed["docker_config"], str(self.base / ".docker"))
        self.assertEqual(observed["linger"], "unknown")
        self.assertFalse(any("use" in command for command in self.writes))
        self.writes.clear()
        selected = observed["engine"] | {"context": "selected-context", "builder": "selected-builder"}
        self.contexts["selected-context"] = self.target.endpoint
        self.target.private_network = False
        reuse = self.target.propose(selected)
        self.assertEqual(reuse["action"], "reuse", reuse)
        self.assertEqual(self.target.apply(reuse)["engine"], selected)
        self.assertEqual(self.writes, [])

    def test_shared_or_drifted_target_stops_before_writes(self):
        plan = self.target.propose()
        with patch.object(self.target, "docker_config", self.base / "other-store"):
            with self.assertRaisesRegex(ValueError, "Docker context store changed"):
                self.target.apply(plan)
        self.runtime_tool.write_text("changed fixture tool")
        with self.assertRaisesRegex(ValueError, "executable drift"):
            self.target.apply(plan)
        plan = self.target.propose()
        self.contexts["devteam-sample"] = "unix:///foreign.sock"
        self.assertEqual(self.target.propose()["action"], "conflict")
        with self.assertRaisesRegex(ValueError, "drift"):
            self.target.apply(plan)
        self.target.private_network = False
        shared = {"context": "shared", "endpoint": "unix:///foreign.sock",
                  "daemon_id": "shared", "rootless": True, "builder": "shared"}
        shared_plan = self.target.propose(shared)
        self.assertEqual(shared_plan["action"], "conflict")
        self.assertEqual(shared_plan["reason"], "reuse requires this team's dedicated socket")
        self.assertEqual(self.writes, [])
        self.target.private_network = True
        duplicate = shared | {"endpoint": self.target.endpoint}
        self.assertEqual(self.target.propose(assigned={"other-team": duplicate})["action"], "conflict")
        with self.assertRaisesRegex(ValueError, "assignments changed"):
            self.target.apply(plan, assigned={"other-team": duplicate})
        self.assertFalse(self.target.unit_file.exists())
        self.assertEqual(self.writes, [])

    def test_interrupted_create_resumes_without_another_start(self):
        plan = self.target.propose()
        write = self.target.command.side_effect

        def fail_context(*args):
            if args[:3] == ("docker", "context", "create"):
                raise ValueError("fixture interrupted before Context creation")
            return write(*args)

        self.target.command.side_effect = fail_context
        with self.assertRaisesRegex(ValueError, "fixture interrupted"):
            self.target.apply(plan)
        self.target.command.side_effect = write
        result = self.target.apply(plan, resume=True)
        self.assertEqual(self.target.readback(plan, expected=result["engine"]), result)
        self.assertEqual(sum("start" in args for args in self.writes), 1)
        self.assertEqual(sum(args[:3] == ("docker", "context", "create") for args in self.writes), 1)

    def test_launcher_snapshot_retains_prior_binding_and_exact_bytes(self):
        project = self.base / "project"
        install = project / "dev"
        project.mkdir()
        self.assertIsNone(launcher_snapshot(project)["before"])
        install.mkdir()
        prior = {"endpoint": "unix:///old.sock", "daemon_id": "old"}
        checkout = project / "app"
        checkout.mkdir()
        (checkout / ".git").mkdir()
        pointer = checkout / "AGENTS.md"
        pointer.write_text("# local guide\n")
        pointer.chmod(0o640)
        (install / "dev.json").write_text(json.dumps({
            "engine": prior, "checkouts": {"app": {"host_path": str(checkout)}},
        }))
        launcher = install / "dev.sh"
        launcher.write_text("# local edit\n")
        snapshot = launcher_snapshot(project)
        self.assertEqual(snapshot["before"]["engine"], prior)
        self.assertEqual(snapshot["before"]["files"], snapshot["inventory"])
        self.assertEqual(snapshot["before"]["pointers"], snapshot["pointers"])
        self.assertEqual(snapshot["before"]["pointers"][str(pointer)]["mode"], 0o640)
        pointer.chmod(0o600)
        self.assertNotEqual(snapshot["before"], launcher_snapshot(project)["before"])
        pointer.chmod(0o640)
        launcher.write_text("# another edit\n")
        self.assertNotEqual(snapshot, launcher_snapshot(project))


if __name__ == "__main__":
    unittest.main()
