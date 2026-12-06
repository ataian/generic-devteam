"""Build evidence, executable grant contracts and managed-file authority."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

from test_brownfield_planning import local_links

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/build-evidence"
MANIFEST = json.loads((ROOT / "manifest.json").read_text())


class BuildEvidenceTests(unittest.TestCase):
    def test_complete_role_skill_tree_and_targets(self):
        item = MANIFEST["own_skills"]["build-evidence"]
        self.assertEqual(item["targets"], {"hermes": ["reviewer"], "codex": ["team-codex"]})
        self.assertEqual(item["skill_path"], "skills/build-evidence/SKILL.md")
        self.assertNotIn("build-evidence", MANIFEST["upstream_components"])
        inventory = {path.relative_to(ROOT).as_posix()
                     for path in SKILL.rglob("*") if path.is_file()}
        self.assertEqual(inventory, {
            "skills/build-evidence/SKILL.md",
            "skills/build-evidence/references/jfr-observer.md",
            "skills/build-evidence/references/portless-testcontainers.md",
            "skills/build-evidence/references/production-build-selectors.md",
        })
        self.assertTrue(inventory.issubset(set(MANIFEST["files"])))
        local_links(SKILL)

    def grant_section(self):
        setup = (ROOT / "references/setup.md").read_text()
        return setup.split("### Project command grants", 1)[1].split(
            "### Planner Kanban tools", 1)[0]

    def grant_block(self):
        return self.grant_section().split("```sh\n", 1)[1].split("\n```", 1)[0]

    def run_grant_block(self, block, dev, demo, seed=None, extra="", env_extra=None,
                        expect_failure=False):
        """Run the documented merge procedure against a fake native CLI."""
        stub = '''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
profile = None
if args[:1] == ["-p"]:
    profile = args[1]
    args = args[2:]
if len(args) >= 3 and args[0] == "config":
    action, key = args[1], args[2]
    state = os.path.join(os.environ["GRANT_STATE"], str(profile) + ".json")
    if action == "get" and key == "command_allowlist" and args[3:] == ["--json"]:
        data = open(state).read() if os.path.exists(state) else "[]"
        if os.environ.get("GRANT_TRUNCATE_READBACK") and os.path.exists(state + ".set"):
            data = json.dumps(json.loads(data)[:-1])
        print(data)
        sys.exit(0)
    if action == "set" and key == "command_allowlist" and len(args) == 4:
        with open(state, "w") as stream:
            stream.write(args[3])
        with open(state + ".set", "a") as stream:
            stream.write("set\\n")
        sys.exit(0)
sys.exit(2)
'''
        with tempfile.TemporaryDirectory(prefix="maker-grants-") as raw:
            root = Path(raw)
            bin_dir = root / "bin"
            state_dir = root / "state"
            bin_dir.mkdir()
            state_dir.mkdir()
            hermes = bin_dir / "hermes"
            hermes.write_text(stub)
            hermes.chmod(0o755)
            for profile, entries in (seed or {}).items():
                (state_dir / f"{profile}.json").write_text(json.dumps(entries))
            lines = []
            for line in block.splitlines():
                if line.startswith("DEMO_ENTRYPOINT="):
                    line = "DEMO_ENTRYPOINT=" + (shlex.quote(demo) if demo else "''")
                lines.append(line)
            script = root / "grants.sh"
            script.write_text("\n".join(lines) + "\n" + extra)
            environment = os.environ.copy()
            environment["PATH"] = f"{bin_dir}:{environment['PATH']}"
            environment["GRANT_STATE"] = str(state_dir)
            environment["PROJECT_DIR"] = str(Path(dev).parent.parent) if dev else str(root)
            environment["DEV_PROJECT_STATE"] = "installed" if dev else "absent"
            environment["PLANNER_PROFILE"] = "planner"
            environment["CODER_PROFILE"] = "coder"
            environment["REVIEWER_PROFILE"] = "reviewer"
            environment.update(env_extra or {})
            result = subprocess.run(["bash", "-eu", str(script)], env=environment,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.last_grant_stderr = result.stderr.decode()
            self.last_grant_stdout = result.stdout.decode()
            if expect_failure:
                self.assertNotEqual(result.returncode, 0, result.stdout.decode())
            else:
                self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.grant_writes = {path.name.split(".")[0]: len(path.read_text().splitlines())
                                 for path in state_dir.glob("*.set")}
            return {profile: json.loads((state_dir / f"{profile}.json").read_text())
                    for profile in ("planner", "coder", "reviewer")
                    if (state_dir / f"{profile}.json").exists()}

    def test_bound_dev_grants_converge_without_rewriting_correct_roles(self):
        with tempfile.TemporaryDirectory(prefix="maker-bound-project-") as raw:
            dev = Path(raw) / "dev" / "dev.sh"
            dev.parent.mkdir()
            dev.write_text("#!/bin/sh\nexit 99\n")
            dev.chmod(0o755)
            docker = ["docker", "docker *", "docker-compose", "docker-compose *"]
            original = {role: docker + [f"local-{role} *", f"local-{role}"]
                        for role in ("planner", "coder", "reviewer")}
            path = shlex.quote(str(dev))
            expected = {role: entries + [path, f"{path} *"] for role, entries in original.items()}
            partial = {**expected, "reviewer": expected["reviewer"][:-1]}
            block = self.grant_block()
            for case, before, after, writes in (
                ("fresh", original, expected, {"planner": 1, "coder": 1, "reviewer": 1}),
                ("partial", partial, expected, {"reviewer": 1}),
                ("repeat", expected, expected, {}),
                ("absent", original, original, {}),
            ):
                with self.subTest(case=case):
                    launcher = "" if case == "absent" else str(dev)
                    if case == "absent":
                        dev.unlink()
                    self.assertEqual(self.run_grant_block(block, launcher, "", before), after)
                    self.assertEqual(self.grant_writes, writes)

    def test_demo_and_docker_grants_preserve_existing_entries(self):
        block = self.grant_block()
        demo = "/opt/demo app/bin/demo"
        existing = {
            "coder": ["unrelated-tool run", "docker", "docker *", "docker-compose"],
            "reviewer": ["docker", "docker *", "docker-compose", "docker-compose *", "keep-me"],
        }
        lists = self.run_grant_block(block, "", demo, existing)
        docker = ["docker", "docker *", "docker-compose", "docker-compose *"]
        self.assertEqual(lists, {
            "planner": docker + [shlex.join([demo, verb]) for verb in ("status", "retire")],
            "coder": existing["coder"] + ["docker-compose *"] +
                     [shlex.join([demo, verb]) for verb in ("start", "status")],
            "reviewer": existing["reviewer"] + [shlex.join([demo, "status"])],
        })

    def test_project_grant_merge_rejects_glob_launcher_entries(self):
        block = self.grant_block()
        demo = "/opt/demo/bin/demo"
        seed = self.run_grant_block(block, "", demo)
        for pattern in ("/fixture/dev/dev.sh *", f"{demo} ?", f"{demo} [AB]"):
            with self.subTest(pattern=pattern):
                extra = f'merge_grants "$CODER_PROFILE" {shlex.quote(pattern)}\n'
                lists = self.run_grant_block(block, "", demo, seed, extra=extra,
                                             expect_failure=True)
                self.assertIn("glob metacharacter", self.last_grant_stderr)
                self.assertEqual(lists, seed)
                self.assertEqual(self.grant_writes, {})

    def test_dev_grant_preview_and_input_failures_do_not_write(self):
        definitions = self.grant_block().split("# Setup application only.", 1)[0]
        with tempfile.TemporaryDirectory(prefix="maker-bound-project-") as raw:
            dev = Path(raw) / "dev" / "dev.sh"
            dev.parent.mkdir()
            dev.touch(mode=0o755)
            roles = ("planner", "coder", "reviewer")
            seed = {role: [f"keep-{role}"] for role in roles}
            path = shlex.quote(str(dev))
            preview = definitions + "dev_grants preview\n"
            self.assertEqual(self.run_grant_block(preview, str(dev), "", seed), seed)
            proposed = dict(line.split("\t", 1) for line in self.last_grant_stdout.splitlines())
            self.assertEqual({role: json.loads(value) for role, value in proposed.items()},
                             {role: [*seed[role], path, f"{path} *"] for role in roles})
            self.assertEqual(self.grant_writes, {})

            apply = definitions + "dev_grants apply\n"
            malformed = {**seed, "reviewer": [None]}
            self.assertEqual(self.run_grant_block(apply, str(dev), "", malformed,
                                                  expect_failure=True), malformed)
            self.assertIn("not a string list", self.last_grant_stderr)
            self.assertEqual(self.grant_writes, {})

            self.assertEqual(self.run_grant_block(apply, str(dev), "", seed, expect_failure=True,
                                                  env_extra={"DEV_PROJECT_STATE": ""}), seed)
            self.assertIn("unresolved dev launcher installation", self.last_grant_stderr)
            self.assertEqual(self.grant_writes, {})

            dev.unlink()
            self.assertEqual(self.run_grant_block(apply, str(dev), "", seed,
                                                  expect_failure=True), seed)
            self.assertIn("invalid bound dev launcher path", self.last_grant_stderr)
            self.assertEqual(self.grant_writes, {})

    def test_project_grant_blocks_are_independent_of_docker_and_uninstalled_environments(self):
        block = self.grant_block()
        demo = "/opt/demo/bin/demo"
        docker = ["docker", "docker *", "docker-compose", "docker-compose *"]
        absent = self.run_grant_block(block, "", "")
        for role in ("planner", "coder", "reviewer"):
            with self.subTest(role=role, state="absent"):
                self.assertEqual(absent[role], docker)
        demo_only = self.run_grant_block(block, "", demo)
        self.assertEqual(demo_only["planner"][-1], f"{shlex.quote(demo)} retire")
        self.assertFalse(any("dev.sh" in entry for entries in demo_only.values() for entry in entries))

    def test_project_grant_readback_is_compared_with_the_prior_merged_list(self):
        block = self.grant_block()
        demo = "/opt/demo app/bin/demo"
        seed = {"planner": ["keep-me"]}
        lists = self.run_grant_block(block, "", demo, seed)
        self.assertEqual(lists["planner"][0], "keep-me")
        self.assertIn(f"{shlex.quote(demo)} status", lists["planner"])
        self.run_grant_block(block, "", demo, seed, expect_failure=True,
                             env_extra={"GRANT_TRUNCATE_READBACK": "1"})

    def test_conditional_grant_entries_are_opt_in_and_added_once(self):
        block = self.grant_block()
        demo = "/opt/demo/bin/demo"
        line = 'merge_grants "$CODER_PROFILE" "$(entry "$DEMO_ENTRYPOINT" user)"\n'
        lists = self.run_grant_block(block, "", demo, extra=line * 2)
        self.assertNotIn(f"{shlex.quote(demo)} user", self.run_grant_block(block, "", demo)["coder"])
        self.assertEqual(lists["coder"].count(f"{shlex.quote(demo)} user"), 1)
        self.assertEqual(lists["coder"][-1], f"{shlex.quote(demo)} user")
        self.assertIn(line.strip(), self.grant_section())


if __name__ == "__main__":
    unittest.main()
