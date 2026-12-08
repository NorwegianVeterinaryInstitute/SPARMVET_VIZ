"""Start SPARMVET-VIZ inside the container image (the entry point of the image; assets/containers/Dockerfile).

It does what launch.py does for the zip, with the differences of a container:
  - the app listens on 0.0.0.0 inside the container (a published port cannot reach 127.0.0.1 inside it); the person who runs the container
    keeps it private by publishing the port on 127.0.0.1 of the host only (`-p 127.0.0.1:8000:8000`, see docs/deployment/container.qmd);
  - exception, Apptainer: it publishes nothing, the container shares the network of the computer, so 0.0.0.0 would open the app to the whole network. When the
    environment says Apptainer (or Singularity) is running the image, the app listens on 127.0.0.1 and takes the first free port from 8000 (the start text says
    which). Any option written after the image (`--host`, `--port`) replaces these defaults, whatever runs the image;
  - the settings come from, in this order: the file the environment variable SPARMVET_DEPLOYMENT names (a file you mounted), the file mounted at
    /sparmvet/settings/sparmvet_settings.yaml, the settings built into the image (container_settings.yaml: the demo recipes, the folders below);
  - the folders are /sparmvet/my_data (sessions, saves, exports, logs) and /sparmvet/recipes. Mount a folder of the host on each to keep your files
    and your recipes; demo recipe files that are missing in the recipes folder are added at the start (never overwriting a file; the app stops on a listed recipe that is missing);
  - the start text says which folders are mounted from outside and which are inside the container (and so lost when the container is removed).

Run by the image: `python /sparmvet/app/container_start.py`. Extra options (for example --check) are passed on to launch.py.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import Iterable, List, Optional, Set, Tuple

# Python runs with -I (the Dockerfile), so the folder of this file is not on the path: put it first, then launch.py is found.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import launch  # noqa: E402

HERE = launch.HERE
PORT = 8000
LOOPBACK = "127.0.0.1"
SETTINGS_MOUNT = Path("/sparmvet/settings/sparmvet_settings.yaml")
SHIPPED_RECIPES = HERE / "recipes"
RUN_ADVICE = ("The folder is probably owned by another user than the one the container runs as, or (Fedora, RHEL) blocked by SELinux. Run the container as your own user: "
              "podman: add --userns=keep-id:uid=10001,gid=10001; docker: add --user $(id -u):$(id -g); on Fedora or RHEL also write :Z after each mounted folder (-v folder:/sparmvet/my_data:Z). "
              "If the message says the file system is read-only (Apptainer, or --read-only), the image cannot hold your files: mount a folder of yours on /sparmvet/my_data (Apptainer: --bind <your folder>:/sparmvet/my_data).")


def runs_in_apptainer(env: dict) -> bool:
    """True when Apptainer (or Singularity, its older name) runs this image: it sets one of these variables inside every container."""
    return bool(env.get("APPTAINER_CONTAINER") or env.get("SINGULARITY_CONTAINER"))


class StartError(Exception):
    """A plain-words reason the container cannot start."""


def choose_settings(env: dict, mounted: Path = SETTINGS_MOUNT, default: Optional[Path] = None) -> Tuple[Path, str]:
    """(the settings file to use, one line that says where it came from)."""
    default = default or HERE / launch.SETTINGS_NAME
    named = env.get("SPARMVET_DEPLOYMENT")
    if named:
        if not Path(named).is_file():
            raise StartError(f"SPARMVET_DEPLOYMENT names {named}, which is not a file inside the container. Mount your settings file "
                             f"(for example -v /your/folder/{launch.SETTINGS_NAME}:{mounted}:ro) and give the path as the container sees it.")
        return Path(named), f"your file, named by SPARMVET_DEPLOYMENT ({named})"
    if mounted.is_file():
        return mounted, f"your file, mounted at {mounted}"
    return default, "the settings built into the image (the demo configuration)"


def unescape_mount_path(text: str) -> str:
    """The mount point as /proc/self/mountinfo writes it (a space is \\040)."""
    return text.replace("\\040", " ").replace("\\011", "\t").replace("\\012", "\n").replace("\\134", "\\")


def mount_points(mountinfo_text: str) -> Set[str]:
    """The folders the container has mounted from outside or as volumes, from the text of /proc/self/mountinfo (field 5 is the mount point)."""
    points: Set[str] = set()
    for line in mountinfo_text.splitlines():
        fields = line.split()
        if len(fields) > 5:
            points.add(unescape_mount_path(fields[4]))
    return points


def read_mount_points() -> Optional[Set[str]]:
    """The mount points of this container, or None when the system does not tell (then the start text says nothing about mounts)."""
    try:
        return mount_points(Path("/proc/self/mountinfo").read_text(encoding="utf-8"))
    except OSError:
        return None


def is_kept_outside(folder: Path, points: Optional[Set[str]]) -> Optional[bool]:
    """True when `folder` is, or lies in, a mounted folder (not the root of the container); None when that cannot be told."""
    if points is None:
        return None
    path = str(folder)
    return any(point != "/" and (path == point or path.startswith(point.rstrip("/") + "/")) for point in points)


def seed_recipes(shipped: Path, target: Path) -> Optional[List[str]]:
    """Add to the recipes folder every shipped demo recipe file that is MISSING there; the names added, or None when nothing was added.
    A file or folder that already exists is never overwritten (an edited recipe, or a folder filled by an older image, keeps its files)."""
    if shipped.resolve() == target.resolve() or not shipped.is_dir():
        return None
    try:
        target.mkdir(parents=True, exist_ok=True)
        added = []
        for entry in sorted(shipped.iterdir()):
            destination = target / entry.name
            if destination.exists():
                continue
            if entry.is_dir():
                shutil.copytree(entry, destination)
            else:
                shutil.copy2(entry, destination)
            added.append(entry.name)
    except OSError as error:
        raise StartError(f"The app cannot add the demo recipes to the recipes folder {target} ({error.strerror or error}). {RUN_ADVICE}") from error
    return added or None


def address_lines(host: str, port: int) -> List[str]:
    """Where to open the app and what listens: for a published port (0.0.0.0) the host port is the one the person published; for a given address it is that address."""
    if host == "0.0.0.0":
        return [f"  Open in your browser:  http://127.0.0.1:{PORT}   (the host port you published with -p; the commands of the guide publish {PORT} on 127.0.0.1 of your computer only)",
                f"  Inside the container the app listens on 0.0.0.0:{port}; it is reachable from outside only through the port you publish."]
    private = host in (LOOPBACK, "localhost", "::1")
    return [f"  Open in your browser:  http://{host}:{port}",
            f"  The app listens on {host}:{port}" + (" (this computer only: nobody else on the network can open it)." if private
                                                     else ". This address can be reached from other computers on the network; use --host 127.0.0.1 if that is not what you want.")]


def container_banner(port: int, locations: dict, settings: str, seeded: Optional[List[str]], points: Optional[Set[str]], version: str = "", host: str = "0.0.0.0") -> str:
    """The text the user reads in the terminal of the container: where to open it, how to stop it, which folders hold the files and whether they are kept."""
    def where(key: str, mount_hint: str) -> str:
        folder = locations.get(key)
        if folder is None:
            return "?"
        outside = is_kept_outside(folder, points)
        state = {True: "kept outside the container: your files stay when the container is removed",
                 False: f"NOT mounted: stored inside the container and LOST when the container is removed. Keep them with: -v <a folder of your computer>:{mount_hint}",
                 None: "whether it is mounted from outside is not known here"}[outside]
        return f"{folder}   ({state})"
    lines = ["", f"SPARMVET-VIZ{' ' + version if version else ''} is starting in this container. The first start may take up to two minutes.",
             *address_lines(host, port),
             "  To stop: press Ctrl+C here (when started with -it, or with Apptainer), or run `podman stop <name>` / `docker stop <name>` in another window.",
             "",
             f"  Settings in use:               {settings}",
             f"  Your recipes:                  {where('data_analysis_recipes', '/sparmvet/recipes')}",
             f"  Your data, sessions, exports:  {where('user_data', '/sparmvet/my_data')}"]
    if seeded:
        lines.append(f"  Demo files that were missing in your recipes folder were added: {', '.join(seeded)}. Existing files were not changed.")
    lines += ["  To use other folders or settings: mount a settings file (see the guide, docs/deployment/container.qmd).", ""]
    return "\n".join(lines)


def read_version() -> str:
    try:
        for line in (HERE / "VERSION.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith("release:"):
                return "(" + line.split(":", 1)[1].strip() + ")"
    except OSError:
        pass
    return ""


def main(argv: Optional[Iterable[str]] = None, env: Optional[dict] = None) -> int:
    env = os.environ if env is None else env
    extra = list(argv) if argv is not None else sys.argv[1:]
    try:
        settings, source = choose_settings(env)
        try:
            locations = launch.read_locations(settings, HERE)
        except Exception as error:               # a settings file that is not valid YAML: say which file, in plain words
            raise StartError(f"The settings file {settings} cannot be read ({error}). Check that it is valid YAML (the shipped one is a model).") from error
        for key in ("user_data", "data_analysis_recipes"):
            if key in locations:
                problem = launch.check_writable(locations[key], RUN_ADVICE) if key == "user_data" else None
                if problem:
                    raise StartError(problem)
        seeded = seed_recipes(SHIPPED_RECIPES, locations["data_analysis_recipes"]) if "data_analysis_recipes" in locations else None
    except StartError as error:
        print(error, flush=True)
        return 2
    points = read_mount_points()
    version = read_version()
    apptainer = runs_in_apptainer(env)
    arguments = ["--settings", str(settings), "--host", LOOPBACK if apptainer else "0.0.0.0", "--port", "0" if apptainer else str(PORT), "--no-browser", *extra]
    host = launch.parse_args(arguments).host              # the last --host wins, so an option written after the image replaces the default
    return launch.main(arguments, banner_text=lambda port, locs: container_banner(port, locs, source, seeded, points, version, host), quiet_console=False)


if __name__ == "__main__":
    raise SystemExit(main())
