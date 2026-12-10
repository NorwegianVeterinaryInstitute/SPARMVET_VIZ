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
    both folders must be writable (the start stops with a plain sentence when one is not, D-1098); every export is also written in `exports` inside the data folder (D-1095, D-1100);
  - the environment variables SPARMVET_USER_DATA, SPARMVET_RECIPES_DIR and SPARMVET_GALLERY_DIR replace a folder of the settings, SPARMVET_HOST and SPARMVET_PORT the address and the
    port (the defaults are 0.0.0.0 and 8000); a variable wins over the settings file and an option after the image wins over a variable (D-1096, D-1101); the start text says where every value came from;
  - the app runs as any user id (OpenShift, Galaxy, `--user`): its home, the cache folders and the temporary folder are in /tmp (set in the Dockerfile) and are made at the start;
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


TMP_ADVICE = ("A read-only image needs a writable /tmp: add --tmpfs /tmp (Docker, Podman); Apptainer does that by itself. The home folder of the app and its caches are made in /tmp, "
              "or in the folders the variables HOME and XDG_CACHE_HOME name.")


def make_temporary_file(directory: Optional[str]) -> None:
    """Make and remove a temporary file in `directory` (the system's temporary folder when None); raises OSError when that is not possible."""
    import tempfile
    with tempfile.TemporaryFile(dir=directory):
        pass


def ensure_runtime_folders(env: dict) -> None:
    """The folders the programs of the app write in, whatever user id the container runs as (D-1099): HOME, the cache, config and data folders of XDG, the plot library's folder, a TMPDIR.
    Made when missing; a plain StartError when one cannot be written. Only the variables that are set are touched, and the system temporary folder is tried too."""
    for name in ("HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "MPLCONFIGDIR", "TMPDIR"):
        value = env.get(name)
        if value:
            problem = launch.check_writable(Path(value), TMP_ADVICE)
            if problem:
                raise StartError(f"The folder {name} names cannot be used. {problem}")
    try:
        make_temporary_file(env.get("TMPDIR") or None)
    except OSError as error:
        raise StartError(f"The container has no temporary folder it can write in ({error.strerror or error}). {TMP_ADVICE}") from error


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
        shown = (f"http://127.0.0.1:{PORT}   (the host port you published with -p; the commands of the guide publish {PORT} on 127.0.0.1 of your computer only)" if port == PORT
                 else f"http://127.0.0.1:<the host port you published for {port}>   (publish it with -p 127.0.0.1:<host port>:{port}; the app listens on {port} here because SPARMVET_PORT or --port says so)")
        return [f"  Open in your browser:  {shown}",
                f"  Inside the container the app listens on 0.0.0.0:{port}; it is reachable from outside only through the port you publish."]
    private = host in (LOOPBACK, "localhost", "::1")
    return [f"  Open in your browser:  http://{host}:{port}",
            f"  The app listens on {host}:{port}" + (" (this computer only: nobody else on the network can open it)." if private
                                                     else ". This address can be reached from other computers on the network; use --host 127.0.0.1 if that is not what you want.")]


def container_banner(port: int, locations: dict, settings: str, seeded: Optional[List[str]], points: Optional[Set[str]], version: str = "", host: str = "0.0.0.0", startup=None) -> str:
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
    if startup is not None and startup.applied:
        lines += ["", "  Where each value came from:", *startup.origin_lines()]
    lines += ["", "  To use other folders or settings: set the environment variables (SPARMVET_USER_DATA, SPARMVET_RECIPES_DIR, SPARMVET_GALLERY_DIR, SPARMVET_HOST, SPARMVET_PORT) or mount a settings file (see the guide, docs/deployment/container.qmd).", ""]
    return "\n".join(lines)


def read_version() -> str:
    try:
        for line in (HERE / "VERSION.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith("release:"):
                return "(" + line.split(":", 1)[1].strip() + ")"
    except OSError:
        pass
    return ""


def settings_label(settings: Path, default: Optional[Path] = None) -> str:
    """How the start text names the settings file in the lines that say where each value came from."""
    return "settings built into the image" if settings == (default or HERE / launch.SETTINGS_NAME) else f"settings file {settings}"


def main(argv: Optional[Iterable[str]] = None, env: Optional[dict] = None) -> int:
    env = os.environ if env is None else env
    extra = list(argv) if argv is not None else sys.argv[1:]
    seeded: List[Optional[List[str]]] = [None]

    def prepare(startup) -> Optional[str]:
        """After the folders are known (the variables applied), before the app starts: the writable folders, then the demo recipes that are missing."""
        ensure_runtime_folders(env)
        problem = launch.check_writable(startup.locations["user_data"], RUN_ADVICE)
        if problem:
            return problem
        recipes = startup.locations.get("data_analysis_recipes")
        if recipes is not None:
            problem = launch.check_writable(recipes, RUN_ADVICE + " " + launch.recipes_advice())    # D-1098: the recipes folder must be writable
            if problem:
                return problem
            seeded[0] = seed_recipes(SHIPPED_RECIPES, recipes)
        return None

    try:
        settings, source = choose_settings(env)
    except StartError as error:
        print(error, flush=True)
        return 2
    defaults = (LOOPBACK, 0) if runs_in_apptainer(env) else ("0.0.0.0", PORT)      # the default address and port; a variable and then an option after the image replace them (launch.main)
    points, version = read_mount_points(), read_version()
    arguments = ["--settings", str(settings), "--no-browser", *extra]
    try:
        return launch.main(arguments, banner_text=lambda port, locs, startup: container_banner(port, locs, source, seeded[0], points, version, startup.host, startup),
                           quiet_console=False, defaults=defaults, settings_label=lambda path: settings_label(path), before_check=prepare)
    except StartError as error:
        print(error, flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
