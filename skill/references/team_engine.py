#!/usr/bin/env python3
"""Propose and verify a dedicated user Docker engine outside the file updater."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile


NAMES = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*")
ENGINE_FIELDS = {"context", "endpoint", "daemon_id", "rootless", "builder"}
OVERRIDES = {
    "DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_CONFIG", "DOCKER_CERT_PATH",
    "DOCKER_TLS", "DOCKER_TLS_VERIFY", "DOCKER_BUILDKIT", "DOCKER_API_VERSION",
    "DOCKER_CUSTOM_HEADERS", "BUILDX_CONFIG", "BUILDX_BUILDER", "BUILDKIT_HOST",
    "BUILDX_BAKE_FILE", "BUILDX_BAKE_FILE_SEPARATOR",
}
LAUNCHER_FILES = (
    "dev.sh", "helpers/dev-runner.py", "helpers/run-in-tools.sh", "dev.json",
    "Dockerfile", "Dockerfile.dockerignore", "compose.yaml", "AGENTS.md", "toolchain.md",
)
ERRORS = (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def owned(path, kind, *, missing=False, exclusive=True):
    require(path.is_absolute() and path.resolve() == path, f"noncanonical path: {path}")
    try:
        info = path.lstat()
    except FileNotFoundError:
        if missing:
            return None
        raise
    require(kind(info.st_mode) and info.st_uid == os.geteuid()
            and (not exclusive or stat.S_ISSOCK(info.st_mode) or not info.st_mode & 0o022)
            and (not stat.S_ISREG(info.st_mode) or info.st_nlink == 1), f"unsafe type, ownership or mode: {path}")
    return info


def directory(path, *, missing=False, exclusive=True):
    info = owned(path, stat.S_ISDIR, missing=missing, exclusive=exclusive)
    if info is None:
        directory(path.parent, missing=True, exclusive=exclusive)
    return info


def file_state(path, *, exclusive=True):
    info = owned(path, stat.S_ISREG, missing=True, exclusive=exclusive)
    if info is None:
        return None
    return {"sha256": digest(path.read_bytes()), "mode": stat.S_IMODE(info.st_mode)}


def state_for(payload):
    return {"sha256": digest(payload), "mode": 0o600}


def private_parents(path):
    if directory(path, missing=True) is None:
        private_parents(path.parent)
        path.mkdir(mode=0o700)


def create_file(path, payload):
    """Publish a complete file exclusively, without replacing anything."""
    private_parents(path.parent)
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(payload)
        temp.flush()
        os.fsync(temp.fileno())
        os.link(temp.name, path)
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def engine_value(value):
    require(isinstance(value, dict) and value.keys() == ENGINE_FIELDS
            and value["rootless"] is True
            and all(isinstance(value[key], str) and NAMES.fullmatch(value[key])
                    and value[key] != "default" for key in ("context", "builder"))
            and isinstance(value["daemon_id"], str) and value["daemon_id"].strip()
            and isinstance(value["endpoint"], str) and value["endpoint"].startswith("unix:///"),
            "reuse requires the five verified rootless engine fields and an explicit non-default Context/builder")
    return value


def executable(name, *, search=None, optional=False):
    found = shutil.which(name, path=search)
    if found is None and optional:
        return None
    require(found, f"missing rootless prerequisite: {name}")
    path = Path(found).resolve(strict=True)
    require(re.fullmatch(r"[/A-Za-z0-9_.+@ -]+", str(path)), f"unsafe executable path: {path}")
    for candidate in (path, *path.parents):
        info = candidate.stat()
        require(info.st_uid in {0, os.geteuid()} and not info.st_mode & 0o022,
                f"unsafe executable ownership or mode: {candidate}")
    require(path.is_file() and os.access(path, os.X_OK), f"not an executable file: {path}")
    return path


def executable_state(path):
    info = path.stat()
    return [str(path), info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_size, info.st_mtime_ns]


class Engine:
    def __init__(self, team, private_network=False):
        require(isinstance(team, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,53}", team),
                "invalid stable team key (1–54 lowercase letters, digits, hyphens or underscores)")
        require(type(private_network) is bool, "private_network must be boolean")
        require(not (overrides := OVERRIDES & os.environ.keys()),
                f"unset Docker target overrides: {', '.join(sorted(overrides))}")
        self.team = team
        self.private_network = private_network
        self.uid = os.geteuid()
        home = Path.home()
        self.runtime = Path(os.environ.get("XDG_RUNTIME_DIR", ""))
        self.name = f"docker-{team}"
        self.unit = f"{self.name}.service"
        self.context = f"devteam-{team}"
        self.socket = self.runtime / self.name / "docker.sock"
        self.endpoint = f"unix://{self.socket}"
        self.data_root = Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")) / self.name
        units = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "systemd/user"
        self.unit_file = units / self.unit
        self.daemon_config = units / f"{self.name}.json"
        self.docker_config = home / ".docker"
        for path in (home, self.runtime, self.data_root, units):
            require(path.is_absolute() and re.fullmatch(r"[/A-Za-z0-9_.+@ -]+", str(path)),
                    f"unsafe or missing engine path: {path}")
        socket_paths = [self.socket]
        if private_network:
            socket_paths.append(self.socket.parent / "rootlesskit/api.sock")
        for path in socket_paths:
            require(len(os.fsencode(path)) < 108, f"Unix socket path is too long: {path}")
        for first, second in ((self.data_root, self.runtime), (self.data_root, units), (self.runtime, units)):
            require(not (first.is_relative_to(second) or second.is_relative_to(first)),
                    f"engine directories overlap: {first} and {second}")

    def command(self, *args):
        result = subprocess.run([executable(args[0]), *args[1:]], capture_output=True, text=True, timeout=90,
                                env=os.environ | {"LC_ALL": "C"})
        require(result.returncode == 0,
                f"{' '.join(args)}: {result.stderr.strip() or f'exit {result.returncode}'}")
        return result.stdout.strip()

    def systemctl(self, *args):
        return self.command("systemctl", "--user", *args)

    def cli_defaults(self):
        return {"context": self.command("docker", "context", "show"),
                "config": file_state(self.docker_config / "config.json"),
                "builder": file_state(self.docker_config / "buildx/current")}

    def linger(self):
        try:
            value = self.command("loginctl", "show-user", str(self.uid), "-p", "Linger", "--value")
        except ERRORS:
            value = ""
        return value if value in {"yes", "no"} else "unknown"

    def service(self):
        fields = ("LoadState", "ActiveState", "FragmentPath", "DropInPaths", "ControlGroup",
                  "UnitFileState", "NeedDaemonReload")
        output = self.systemctl("show", "--all", *(f"--property={field}" for field in fields), self.unit)
        state = dict(line.split("=", 1) for line in output.splitlines())
        require(set(fields) <= state.keys(), f"incomplete user systemd readback: {self.unit}")
        return state

    def context_endpoint(self, name):
        names = self.command("docker", "context", "ls", "--format", "{{.Name}}").splitlines()
        if name not in names:
            return None
        return self.command("docker", "context", "inspect", name, "--format", "{{.Endpoints.docker.Host}}")

    def builder_instance(self, builder):
        return self.docker_config / "buildx/instances" / builder

    def verify_builder(self, context, builder):
        # Buildx may open a store lock even for inspect. Use a disposable store
        # and a single Context with the same verified endpoint.
        instance = self.builder_instance(builder)
        with tempfile.TemporaryDirectory(prefix="maker-buildx-") as temp:
            config = Path(temp)
            metadata = config / "contexts/meta" / digest(context.encode())
            metadata.mkdir(parents=True)
            (metadata / "meta.json").write_text(json.dumps({
                "Name": context, "Endpoints": {"docker": {"Host": self.endpoint}},
            }))
            plugins = config / "cli-plugins"
            plugins.mkdir()
            (plugins / "docker-buildx").symlink_to(self.buildx_executable())
            if file_state(instance) is not None:
                saved = json.loads(instance.read_text())
                nodes = saved.get("Nodes")
                require(saved.get("Name") == builder and saved.get("Driver") == "docker" and not saved.get("Dynamic")
                        and isinstance(nodes, list) and len(nodes) == 1
                        and isinstance(nodes[0], dict) and nodes[0].get("Endpoint") in {context, self.endpoint}
                        and not any(nodes[0].get(key) for key in ("DriverOpts", "Files", "Flags")),
                        "expected an explicit single-node Docker-driver builder on the team endpoint")
                destination = config / "buildx/instances" / builder
                destination.parent.mkdir(parents=True)
                destination.write_text(json.dumps(saved))
            else:
                require(builder == context, "selected builder is not the Context-backed builder")
            result = self.command("docker", "--config", str(config), "--context", context, "buildx", "inspect", builder)
        sections = re.split(r"^Nodes:[ \t]*$", result, flags=re.M)
        fields = re.compile(r"^(Name|Driver|Endpoint):[ \t]*(.*?)[ \t]*$", re.M)
        require(len(sections) == 2 and not re.search(r"^Error:", result, flags=re.M)
                and fields.findall(sections[0]) == [("Name", builder), ("Driver", "docker")]
                and len(nodes := fields.findall(sections[1])) == 2 and nodes[0][0] == "Name"
                and nodes[1][0] == "Endpoint" and nodes[1][1] in {context, self.endpoint},
                "Buildx did not read back the selected Docker-driver builder on the team endpoint")

    def daemon(self, service):
        self.check_loaded(service)
        require(service["ActiveState"] == "active", f"team service is not active: {self.unit}")
        directory(self.data_root)
        identity = owned(self.socket, stat.S_ISSOCK)
        with socket.socket(socket.AF_UNIX) as connection:
            connection.settimeout(5)
            connection.connect(str(self.socket))
            pid, uid, _ = struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        require(pid > 0 and uid == self.uid, "team socket has a different daemon owner")
        process = Path("/proc") / str(pid)
        groups = [line.split(":", 2)[-1] for line in (process / "cgroup").read_text().splitlines()]
        group = service["ControlGroup"]
        require(group and any(value == group or value.startswith(group + "/") for value in groups)
                and (process / "comm").read_text().strip() == "dockerd",
                f"socket peer is not dockerd in {self.unit}")
        argv = [os.fsdecode(arg) for arg in (process / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")]
        hosts = []
        for index, word in enumerate(argv):
            if word in ("--host", "-H"):
                require(index + 1 < len(argv), "missing dockerd host argument")
                hosts.append(argv[index + 1])
            elif word.startswith("--host="):
                hosts.append(word.split("=", 1)[1])
            elif word.startswith("-H") and len(word) > 2:
                hosts.append(word[2:].removeprefix("="))
        require(hosts == [self.endpoint], "dockerd must explicitly listen on only the dedicated Unix socket")
        info = json.loads(self.command("docker", "--host", self.endpoint, "info", "--format", "{{json .}}"))
        daemon_id = info["ID"]
        require(isinstance(daemon_id, str) and daemon_id.strip()
                and "name=rootless" in [item.split(",", 1)[0] for item in info["SecurityOptions"]]
                and info["DockerRootDir"] == str(self.data_root),
                "expected the dedicated rootless daemon with the approved data root")
        after = owned(self.socket, stat.S_ISSOCK)
        require((identity.st_dev, identity.st_ino) == (after.st_dev, after.st_ino),
                "daemon socket changed during readback")
        return daemon_id

    def prerequisites(self, *, create):
        require(self.uid != 0, "rootless Docker requires the non-root team operator")
        runtime = directory(self.runtime)
        require(not runtime.st_mode & 0o077 and os.access(self.runtime, os.W_OK | os.X_OK),
                f"XDG_RUNTIME_DIR must be private and writable: {self.runtime}")
        directory(self.data_root, missing=True)
        directory(self.unit_file.parent, missing=True)
        tools = ["newuidmap", "newgidmap", "systemctl", "docker"]
        if create:
            tools += ["dockerd-rootless.sh", "dockerd"]
            require(executable("docker-rootlesskit", optional=True) or executable("rootlesskit", optional=True),
                    "missing RootlessKit executable")
            if self.private_network:
                tools += ["slirp4netns"]
        for tool in tools:
            executable(tool)
        user = pwd.getpwuid(self.uid).pw_name
        for kind in ("uid", "gid"):
            if shutil.which("getsubids"):
                args = ["getsubids"] + (["-g"] if kind == "gid" else []) + [user]
                sizes = [line.split()[-1] for line in self.command(*args).splitlines() if line.split()]
            else:
                source = Path(f"/etc/sub{kind}")
                sizes = [fields[2] for line in source.read_text().splitlines()
                         if len(fields := line.split(":")) == 3 and fields[0] in {user, str(self.uid)}]
            require(any(size.isdecimal() and int(size) >= 65536 for size in sizes),
                    f"missing sub{kind} allocation of at least 65536 IDs for {user}")
        self.buildx_executable()

    def buildx_executable(self):
        # Match the Skill's private Buildx store: user plugin, then packaged locations.
        search = ":".join([str(self.docker_config / "cli-plugins"), "/usr/local/lib/docker/cli-plugins",
                           "/usr/local/libexec/docker/cli-plugins", "/usr/lib/docker/cli-plugins",
                           "/usr/libexec/docker/cli-plugins"])
        return executable("docker-buildx", search=search)

    def cli_tools(self):
        return {name: executable_state(path) for name, path in {
            "docker": executable("docker"), "systemctl": executable("systemctl"),
            "docker-buildx": self.buildx_executable(),
        }.items()}

    def service_tools(self):
        names = ["dockerd-rootless.sh", "dockerd", "newuidmap", "newgidmap"]
        tools = {name: executable(name) for name in names}
        for name in ("docker-rootlesskit", "rootlesskit", "slirp4netns", "pasta", "vpnkit", "gvisor-tap-vsock"):
            if (path := executable(name, optional=True)) is not None:
                tools[name] = path
        return tools

    def unit_text(self, tools):
        paths = ":".join(dict.fromkeys([*(str(path.parent) for path in tools.values()),
                                      "/usr/local/sbin", "/usr/local/bin", "/usr/sbin", "/usr/bin", "/sbin", "/bin"]))
        env = {
            "PATH": paths,
            "DOCKERD": str(tools["dockerd"]),
            "XDG_RUNTIME_DIR": str(self.socket.parent),
            "DOCKERD_ROOTLESS_ROOTLESSKIT_STATE_DIR": str(self.socket.parent / "rootlesskit"),
            "DOCKERD_ROOTLESS_ROOTLESSKIT_FLAGS": "",
            "DOCKERD_ROOTLESS_ROOTLESSKIT_NET": "slirp4netns" if self.private_network else "",
            "DOCKERD_ROOTLESS_ROOTLESSKIT_PORT_DRIVER": "none" if self.private_network else "",
            "DOCKERD_ROOTLESS_ROOTLESSKIT_DISABLE_HOST_LOOPBACK": "true",
            "DOCKERD_ROOTLESS_ROOTLESSKIT_DETACH_NETNS": "false" if self.private_network else "true",
        }
        exec_argv = [
            str(tools["dockerd-rootless.sh"]), f"--host={self.endpoint}", f"--data-root={self.data_root}",
            f"--config-file={self.daemon_config}", f"--exec-root={self.socket.parent / 'exec'}",
            f"--pidfile={self.socket.parent / 'dockerd.pid'}",
        ]
        lines = [
            "[Unit]", f"Description=Rootless Docker engine for {self.team}", "",
            "[Service]", "Type=notify", "NotifyAccess=all", "Delegate=yes", "TimeoutStartSec=60", "UMask=0077",
            f"RuntimeDirectory={self.name}", "RuntimeDirectoryMode=0700",
            "UnsetEnvironment=_DOCKERD_ROOTLESS_CHILD _DOCKERD_ROOTLESS_SELINUX "
            "CONTAINERD_ROOTLESS_ROOTLESSKIT_STATE_DIR LISTEN_FDS LISTEN_PID LISTEN_FDNAMES",
            *(f'Environment="{key}={value}"' for key, value in env.items()),
            "ExecStart=" + " ".join(f'"{arg}"' for arg in exec_argv),
            "", "[Install]", "WantedBy=default.target", "",
        ]
        return "\n".join(lines)

    def check_loaded(self, service):
        require(service["LoadState"] == "loaded" and service["FragmentPath"] == str(self.unit_file)
                and not service.get("DropInPaths") and service.get("NeedDaemonReload") != "yes"
                and file_state(self.unit_file) is not None,
                f"user systemd unit is missing, shadowed or changed: {self.unit_file}")

    def snapshot(self, context, builder):
        return {
            "unit": file_state(self.unit_file), "daemon_config": file_state(self.daemon_config),
            "runtime_exists": directory(self.socket.parent, missing=True) is not None,
            "data_exists": directory(self.data_root, missing=True) is not None,
            "service": self.service(), "context_endpoint": self.context_endpoint(context),
            "builder_instance": file_state(self.builder_instance(builder)),
            "cli_defaults": self.cli_defaults(), "cli_tools": self.cli_tools(),
        }

    def check_assignment(self, assigned, context, builder, daemon_id=None):
        require(isinstance(assigned, dict), "expected mapping of other team keys to verified bindings")
        for key, value in assigned.items():
            value = engine_value(value)
            require(key != self.team and value["endpoint"] != self.endpoint
                    and value["context"] != context and value["builder"] != builder
                    and value["daemon_id"] != daemon_id, f"binding conflicts with team assignment: {key}")

    def binding(self, current, context, builder):
        require(current["context_endpoint"] == self.endpoint, f"Context {context} does not resolve to {self.endpoint}")
        daemon_id = self.daemon(current["service"])
        self.verify_builder(context, builder)
        require(self.context_endpoint(context) == self.endpoint, f"Context changed during readback: {context}")
        return dict(context=context, endpoint=self.endpoint, daemon_id=daemon_id, rootless=True, builder=builder)

    def scope(self):
        return {"uid": self.uid, "unit": str(self.unit_file), "daemon_config": str(self.daemon_config),
                "endpoint": self.endpoint, "data_root": str(self.data_root)}

    def propose(self, reuse=None, assigned=None):
        assigned = {} if assigned is None else assigned
        plan = dict(team=self.team, private_network=self.private_network, scope=self.scope(), reuse=reuse,
                    docker_config=str(self.docker_config), linger=self.linger())
        try:
            self.prerequisites(create=reuse is None)
            if reuse is not None:
                engine_value(reuse)
                require(not self.private_network, "private network opt-in applies only to a new engine")
                require(reuse["endpoint"] == self.endpoint, "reuse requires this team's dedicated socket")
            context = reuse["context"] if reuse else self.context
            builder = reuse["builder"] if reuse else self.context
            self.check_assignment(assigned, context, builder, reuse["daemon_id"] if reuse else None)
            plan["assignments_digest"] = digest(json.dumps(assigned, sort_keys=True).encode())
            before = self.snapshot(context, builder)
            if reuse is not None:
                require(self.binding(before, context, builder) == reuse, "selected reuse binding differs from live readback")
                return plan | {"action": "reuse", "before": before}
            require(before["service"]["LoadState"] == "not-found" and not before["service"].get("DropInPaths")
                    and not before["service"].get("FragmentPath")
                    and all(not before[key] for key in ("unit", "daemon_config", "runtime_exists", "data_exists",
                                                        "context_endpoint", "builder_instance")),
                    "dedicated targets already exist; select verified reuse or reconcile the conflict")
            tools = self.service_tools()
            return plan | {"action": "create", "before": before, "unit_text": self.unit_text(tools),
                           "service_tools": {name: executable_state(path) for name, path in tools.items()}}
        except ERRORS as error:
            return plan | {"action": "conflict", "reason": str(error)}

    def selected_names(self, plan, assigned):
        require(plan["team"] == self.team and plan["private_network"] is self.private_network
                and plan["scope"] == self.scope() and plan["action"] in {"create", "reuse"},
                "approved engine scope changed or was unresolved")
        # Older proposals did not record the path. Their other scope checks still apply.
        require("docker_config" not in plan or plan["docker_config"] == str(self.docker_config),
                "Docker context store changed since approval")
        require(plan["assignments_digest"] == digest(json.dumps(assigned, sort_keys=True).encode()),
                "other team assignments changed since approval")
        if plan["action"] == "reuse":
            reuse = engine_value(plan["reuse"])
            require(not self.private_network and reuse["endpoint"] == self.endpoint,
                    "invalid approved reuse scope")
            return reuse["context"], reuse["builder"]
        tools = self.service_tools()
        require(plan["reuse"] is None and plan["unit_text"] == self.unit_text(tools)
                and plan["service_tools"] == {name: executable_state(path) for name, path in tools.items()},
                "approved unit content or service executable drift")
        return self.context, self.context

    def check_create_state(self, plan, current, *, fresh):
        before = plan["before"]
        require(before["service"]["LoadState"] == "not-found" and not any(
            before[key] for key in ("unit", "daemon_config", "runtime_exists", "data_exists",
                                    "context_endpoint", "builder_instance")), "invalid approved create before-state")
        require(current["cli_defaults"] == before["cli_defaults"] and current["cli_tools"] == before["cli_tools"],
                "Docker CLI default or executable drift")
        if fresh:
            require(current == before, "engine target drift since approval")
            return
        service = current["service"]
        require(current["unit"] in (None, state_for(plan["unit_text"].encode()))
                and current["daemon_config"] in (None, state_for(b"{}\n"))
                and current["context_endpoint"] in (None, self.endpoint)
                and current["builder_instance"] is None
                and not service.get("DropInPaths") and service.get("FragmentPath", "") in ("", str(self.unit_file))
                and service["LoadState"] in {"not-found", "loaded"},
                "engine target drift from approved create outputs")
        if current["runtime_exists"] or current["data_exists"] or current["context_endpoint"]:
            require(current["unit"] is not None and current["daemon_config"] is not None
                    and service["LoadState"] == "loaded", "unexplained dedicated runtime, data or Context state")

    def readback(self, plan, *, expected=None, assigned=None):
        assigned = {} if assigned is None else assigned
        context, builder = self.selected_names(plan, assigned)
        current = self.snapshot(context, builder)
        if plan["action"] == "create":
            self.check_create_state(plan, current, fresh=False)
            require(current["unit"] is not None and current["daemon_config"] is not None
                    and current["service"].get("UnitFileState") == "enabled", "team unit is not fully provisioned")
        else:
            require(current == plan["before"], "engine reuse target drift since approval")
            expected = plan["reuse"] if expected is None else expected
            require(expected == plan["reuse"], "readback expectation differs from approved reuse")
        binding = self.binding(current, context, builder)
        require(expected is None or binding == engine_value(expected), "verified engine binding drift")
        self.check_assignment(assigned, context, builder, binding["daemon_id"])
        return {"engine": binding, "docker_config": str(self.docker_config),
                "linger": self.linger(), "scope": self.scope(), "readback": current}

    def apply(self, plan, *, resume=False, expected=None, assigned=None):
        assigned = {} if assigned is None else assigned
        context, builder = self.selected_names(plan, assigned)
        self.prerequisites(create=plan["action"] == "create")
        lock = os.open(self.runtime, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.check_assignment(assigned, context, builder, expected["daemon_id"] if expected else None)
            if plan["action"] == "reuse" or expected is not None:
                return self.readback(plan, expected=expected, assigned=assigned)
            current = self.snapshot(context, builder)
            self.check_create_state(plan, current, fresh=not resume)
            if current["unit"] is None:
                create_file(self.unit_file, plan["unit_text"].encode())
            if current["daemon_config"] is None:
                create_file(self.daemon_config, b"{}\n")
            service = self.service()
            require(file_state(self.unit_file) == state_for(plan["unit_text"].encode())
                    and file_state(self.daemon_config) == state_for(b"{}\n")
                    and not service.get("DropInPaths") and service.get("FragmentPath", "") in ("", str(self.unit_file)),
                    "team service files changed before load")
            if service["LoadState"] == "not-found" or service.get("NeedDaemonReload") == "yes":
                self.systemctl("daemon-reload")
                service = self.service()
            self.check_loaded(service)
            if service["ActiveState"] != "active":
                require(self.context_endpoint(context) is None and not self.socket.exists(),
                        "interrupted engine has a Context or a remaining socket; inspect before restart")
                self.systemctl("start", self.unit)
                service = self.service()
            daemon_id = self.daemon(service)
            self.check_assignment(assigned, context, builder, daemon_id)
            endpoint = self.context_endpoint(context)
            if endpoint is None:
                require(self.daemon(self.service()) == daemon_id and self.context_endpoint(context) is None
                        and file_state(self.builder_instance(builder)) is None,
                        "Context or builder appeared before create")
                self.command("docker", "context", "create", context, "--docker", f"host={self.endpoint}")
            else:
                require(resume and endpoint == self.endpoint, "Context changed before create")
            if service.get("UnitFileState") != "enabled":
                self.check_loaded(self.service())
                self.systemctl("enable", self.unit)
            return self.readback(plan, expected=dict(context=context, builder=builder, endpoint=self.endpoint,
                                                    daemon_id=daemon_id, rootless=True), assigned=assigned)
        finally:
            os.close(lock)


def launcher_snapshot(project):
    project = Path(project)
    directory(project, exclusive=False)
    install = project / "dev"
    if directory(install, missing=True, exclusive=False) is None:
        return {"project": str(project), "before": None, "inventory": {}, "pointers": {}}
    directory(install / "helpers", missing=True, exclusive=False)
    inventory = {name: state for name in LAUNCHER_FILES if (state := file_state(install / name, exclusive=False)) is not None}
    require("dev.json" in inventory and "dev.sh" in inventory, f"incomplete existing launcher: {install}")
    config = json.loads((install / "dev.json").read_text())
    pointers = {}
    for value in config["checkouts"].values():
        checkout = Path(value["host_path"])
        directory(checkout, exclusive=False)
        if (checkout / ".git").exists():
            pointer = checkout / "AGENTS.md"
            if (state := file_state(pointer, exclusive=False)) is not None:
                pointers[str(pointer)] = state
    before = {"engine": config.get("engine"), "files": inventory, "pointers": pointers}
    return {"project": str(project), "before": before, "inventory": inventory, "pointers": pointers}


def read_input(path):
    if path is None:
        return None
    require(file_state(path) is not None, f"missing input: {path}")
    require(path.stat().st_mode & 0o077 == 0, f"expected private input: {path}")
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    propose = sub.add_parser("propose")
    propose.add_argument("--team", required=True)
    propose.add_argument("--private-network", action="store_true")
    propose.add_argument("--reuse", type=Path)
    propose.add_argument("--assignments", required=True, type=Path)
    for name in ("apply", "readback"):
        command = sub.add_parser(name)
        command.add_argument("--proposal", required=True, type=Path)
        command.add_argument("--expect", type=Path)
        command.add_argument("--assignments", required=True, type=Path)
        if name == "apply":
            command.add_argument("--resume", action="store_true")
    launcher = sub.add_parser("launcher")
    launcher.add_argument("--project", required=True, type=Path)
    args = parser.parse_args()
    if args.action == "launcher":
        result = launcher_snapshot(args.project)
    else:
        assigned = read_input(args.assignments)
        if args.action == "propose":
            result = Engine(args.team, args.private_network).propose(read_input(args.reuse), assigned)
        else:
            plan = read_input(args.proposal)
            target = Engine(plan["team"], plan["private_network"])
            options = {"expected": read_input(args.expect), "assigned": assigned}
            if args.action == "apply":
                result = target.apply(plan, resume=args.resume, **options)
            else:
                result = target.readback(plan, **options)
    print(json.dumps(result, indent=2))
    return 2 if result.get("action") == "conflict" else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ERRORS as error:
        print(f"team engine: {error}", file=sys.stderr)
        sys.exit(2)
