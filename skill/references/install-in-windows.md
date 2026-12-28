# Native Windows Hermes with WSL2 development

Use this optional path **before** [setup](setup.md), resume or [update](update.md) on Windows. Keep the existing roles, approvals, delivery order, source pins and [verification](verification.md). This is a setup recipe with a read-only helper, not an unattended installer or a Windows port of the POSIX updater. A Linux-only team follows the original recipe.

**Support boundary:** preview and verify Windows profile copies and Linux tool bindings. Mixed-home updater initialization and rollback are not supported. Disclose this before writes. If a standard updatable installation is mandatory, stop at inventory. Otherwise get explicit approval for partial setup and identify the missing baseline at handover. Never edit a live profile to test this recipe.

## Choose the runtime before the artifact

- Windows owns the existing Hermes, three role homes, board, gateway, dispatcher and private journal. Keep the package outside discovery and expose the [wrapper](main-agent-wrapper.md) only. Git Bash is a Windows shell, not the Linux tool runtime.
- WSL2 owns Git, Bash, Team-Codex, the selected analysis tools, rootless Docker, builds and tests. Reuse an approved distribution and non-root account. No second Hermes, global client switch or startup job. Windows profiles under one account are not filesystem isolation.
- First inspect `wsl.exe --list --verbose`. Verify the named distribution is version 2. A probe can start a stopped instance and its services; obtain approval if needed. From the package root, use a verified native Windows Python and pass arguments separately:

```text
python -B references/windows_wsl.py probe --distro DISTRO --user USER --project WINDOWS_DIRECTORY
```

The [helper](windows_wsl.py) checks UID, Linux `uname -m`, an existing canonical directory and both `wslpath` directions. Record both paths; check the mount with `findmnt -T` and compare the same source file from both sides. Work inside the actual repo, not a parent collection. Select pinned **Linux** assets for the reported architecture (`aarch64` → ARM64, `x86_64` → AMD64); verify origin, digest, executable and dependencies including the Codex execution helper. Stop on unknown architectures. An architecture mapping is not a hardware qualification.

## Paths, rights and engine

1. Verify native Windows ACLs for profile homes, backups, journal and staging. Check `fchmod` and `fstat` on a disposable file on the intended Linux mount. Keep separate process `HOME`, `CODEX_HOME`, cache, persistent marketplace source and Planner engine export on private Linux storage (directories 0700, private files 0600). Never replace ownership checks with Windows mount modes or change global mounts. Keep team Git identity local to its process home.
2. In WSL verify the user manager, private runtime directory, subordinate IDs, UID/GID helpers, rootless tools, Buildx/Compose plugin search paths and working `bwrap`. Run the original [engine helper](team_engine.py) under the same user and Linux PATH for `propose`, approved `apply` and `readback --expect`. Check daemon ID, endpoint, data root, service ownership, builder and rootless status. A second context pointing at Desktop is not an independent daemon. Keep the five export fields `context`, `endpoint`, `daemon_id`, `rootless`, `builder`; record `docker_config` separately.
3. For each native role preserve existing `agent.system_prompt` content and propose a separate technical note with the approved distribution, user, path pair and launcher. Put the equivalent in Team-Codex `developer_instructions`. Do not change role SOULs or rely on instructions above a Git root. Verify effective loading inside the checkout and at resume. Use an argument list, not a command assembled from user text:

```python
[system_wsl, '-d', distro, '-u', user, '--cd', linux_repo, '--exec',
 '/usr/bin/env', f'PATH={team_bin}:/usr/local/bin:/usr/bin:/bin',
 f'DOCKER_CONFIG={docker_config}', f'DOCKER_CONTEXT={context}',
 'docker', 'info', '--format', '{{.ID}} {{json .SecurityOptions}}']
```

4. Activate Docker defaults and publish the existing team information only **after** all three `dev-environment` copies load. Read both values from each effective role terminal, not test constants. Check `shell_environment_policy.set` separately for Team-Codex start and resume. Compare each unforced probe against the explicit reference context; neither a global switch nor `--context` on the probe. On cold start allow a bounded socket wait; never fall back to Desktop. Install `dev/dev.sh` only during authorized project onboarding. Check its export and test real mount writes under the container UID separately. A restart after idle does not prove continuous operation.

## Windows delivery

Back up existing bytes, ACLs and missing settings. Check for collisions before creation. Profile registration can enable multiplexing: recheck the owner, served profiles, default board, notifier and effective dispatcher `kanban.auto_decompose`. A shared change affects other boards. Check rendered SOUL bytes including the last LF and effective loading with and without a known context size; propose only a measured profile-local limit if truncated. Keep model choices and review policy independent of platform.

**Preview only.** Run the helper from a verified package. Capture stdout as bytes (e.g. `subprocess.run(..., check=True, capture_output=True).stdout`); do not use shell text redirection to live files. Only `skill ROLE NAME` for the following Windows destinations changes one frontmatter line from `platforms: [linux]` to `platforms: [linux, windows]`:

| Role | Names |
|---|---|
| Planner | `brownfield-feature-planning`, `devteam-cleanup`, `plan-versioning-semver`, `dev-environment` |
| Coder | `dev-environment` |
| Reviewer | `build-evidence`, `dev-environment` |

For example, `python -B references/windows_wsl.py skill reviewer build-evidence`. For `dev-environment` first verify the complete external tree against the [manifest](../manifest.json) revision; pass only its pristine `SKILL.md` as binary stdin. The helper does not fetch or authenticate it. Compare each returned file byte-for-byte against the one permitted substitution. Never transform Linux or Team-Codex copies. Visibility does not port POSIX scripts.

**Store recovery.** Use the [confirmed fields](setup.md#bind-the-planner-recovery-invocation) with `windows-store`, verified native paths and the dispatcher board slug. Feed only JSON `{roles, board, triage_recovery}` from confirmed bindings on stdin to `python -B references/windows_wsl.py recovery`. This renders the same launcher without POSIX installer imports. Install beside unmodified `recover_triage.py` and `recovery_runtime.py`. In Git Bash run `sh ./recover-triage --check` from the scripts directory. Require the registered Store package, Windows system PowerShell, live PID/start time and exactly one loaded PM generation matching the current facts. Compare the returned module, interpreter, board and DB. Never pin a Store directory, select the newest folder, change a card as a probe or retry blindly. Other Windows distributions need a separately verified runtime path.

For both previews, compare entire staged trees with original sources plus the named transformations. Scan outside discovery, obtain required approval, recheck target bytes and ACLs, then publish only approved copies by same-volume atomic replacement. Verify ACLs and full byte inventories again. Confirm unique native discovery, actual `skill_view` content and companion references per fresh role process. Check effective plugin identity and native manifest: install success need not activate a multi-adapter plugin. Use only its verified native key, never patch upstream assets.

## Integrations and consent

- Follow [integrations](integrations.md) and only the selected [analysis branch](code-analysis.md). If a Linux writer needs a private YAML lock unavailable on Windows, run the verified writer in a networkless Linux `bwrap` fixture with private temporary homes and no credentials, project mounts or sockets. Compare outputs; deliver the scanned skill, not fixture configuration or locks.
- For Codebase Memory, bind Windows MCP and `pre_llm_call` to the same `wsl.exe` argument prefix, directory, `CBM_CACHE_DIR` and Linux binary. Preserve the hook ID and `hook-augment --dialect hermes`; check actual Windows argument parsing. Team-Codex uses the Linux integration directly. Preserve unrelated hooks. Finalize configuration before personal consent. Verify MCP, hook status and personal trust independently. A terminal window or successful login proves neither hook execution nor Codex tool access.
- Check the native Hindsight adapter, team bank and role tags without a memory write. Keep the service and unrelated banks untouched. Verify Planner-only Mattermost membership, human allowlist, channel and DM separately; resolve masked member status with a targeted membership lookup. If available and approved, reconcile only the Planner home after checking all its adapter differences. Recheck gateway PID, other adapters and the actual connection. Confirm `/sethome` in the intended DM. Never pass credentials in command lines or evidence.

## Update and rollback

In the [private journal](../templates/setup-record.md) record version and commit, roles, path pairs, UID, architecture, tool homes, engine evidence, original and transformed hashes, ACL backups and incomplete checks. Keep configuration readback separate from proven worker, hook, project and resume behavior.

For mixed homes, compare old pristine, delivered and newly rendered bytes in staging. Reconcile local edits explicitly. The existing updater requires POSIX ownership, modes, locks and a Coder-relative Codex home. WSL alone does not satisfy those assumptions for Windows targets. **Do not run `init`, `apply` or `rollback` on mixed homes**, fabricate `installation.json`, weaken checks or call a journal a baseline. Report the exact unsupported step. On a failed authorized delivery stop dependent steps; compare post-write hashes before restoring only the affected approved backups and ACLs. Preserve concurrent changes, existing services, user data and unrelated profiles.
