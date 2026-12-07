"""The container image of the demo: it is built from the release profile (no second list of files), the Dockerfile keeps its promises, and the start-up logic
of the image (which settings, which folders, what the start text says) behaves.

Headless and offline: building the image and starting it is `assets/scripts/smoke_release_image.py` (needs podman or docker and a browser), run by the
release makers and by the workflow `.github/workflows/portable-release.yml` (Linux runner only).

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_container_release.py -q
"""
from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


build = _load("build_portable_release", ROOT / "assets" / "scripts" / "build_portable_release.py")
launch = _load("launch", ROOT / "release" / "launch.py")                      # container_start.py does `import launch`
cstart = _load("container_start", ROOT / "release" / "container_start.py")
DOCKERFILE = (ROOT / "assets" / "containers" / "Dockerfile").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def profile():
    return build.load_profile()


def _stage(profile, flavour, tmp_path_factory):
    stage = tmp_path_factory.mktemp(flavour) / "sparmvet-demo"
    stage.mkdir()
    build.stage_files(profile, flavour, stage)
    return stage


@pytest.fixture(scope="module")
def container_stage(profile, tmp_path_factory):
    return _stage(profile, "container", tmp_path_factory)


@pytest.fixture(scope="module")
def source_stage(profile, tmp_path_factory):
    return _stage(profile, "source", tmp_path_factory)


def files_of(stage: Path) -> set:
    return {p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}


# ---- one list of what ships -------------------------------------------------------------------------------------------------------------------------------------

def test_the_image_holds_the_files_of_the_zip_and_only_its_own_few_more(container_stage, source_stage):
    """No second list: what the container stage has beyond the source zip, and what it lacks, is exactly what the profile names for the container."""
    container, source = files_of(container_stage), files_of(source_stage)
    assert container - source == {"Dockerfile", "container_start.py"}
    assert source - container == {"README.txt", "start-uv.bat", "start-uv.sh", "uv.lock", ".python-version"}, "the container needs no start script of the zip, no lock (it has requirements.txt) and no tester README"
    shared = {f for f in container & source if f != "sparmvet_settings.yaml"}
    for name in sorted(shared)[:400]:
        assert (container_stage / name).read_bytes() == (source_stage / name).read_bytes(), name


def test_what_must_not_ship_is_not_in_the_image_context(container_stage):
    shipped = files_of(container_stage)
    assert not [f for f in shipped if "/tests/" in f or f.startswith(("app/tests", "testing/", ".claude", "FOR_EVE", "tmpAI", "USER_DIRECTORY", "docs/", ".git"))]
    assert not [f for f in shipped if f.startswith(("libs/test_lab", "libs/id_reconciliation"))], "no Test Lab"
    assert not [f for f in shipped if f.startswith("config/app_features/") and f != "config/app_features/release.yaml"], "no developer or qa app features"
    assert not [f for f in shipped if "blueprint_standard" in f or f.startswith("config/ui/agents")], "no BLUEPRINT sidebars, no agent prompts"
    assert not [f for f in shipped if "cgmlst" in f.lower() and f != "recipes/cgmlst_hamming.yaml"], "the cgMLST data is not public: the recipe ships alone"
    assert not [f for f in shipped if f.endswith(".pyc") or "__pycache__" in f or f.endswith((".env", ".key", ".pem"))]
    build.refuse_build_machine_paths(container_stage)


def test_the_requirements_come_from_the_lock_with_hashes(tmp_path):
    assert shutil.which("uv"), "uv is needed to read the lock (the same tool the build uses)"
    count = build.export_requirements(tmp_path / "requirements.txt", ROOT)
    text = (tmp_path / "requirements.txt").read_text(encoding="utf-8")
    assert count >= 50 and "==" in text
    assert text.count("--hash=sha256:") >= count, "every package carries at least one wheel hash"
    assert not text.startswith("#"), "no header: it would name the folder of the build machine"
    assert str(tmp_path) not in text and str(Path.home()) not in text
    for name in ("shiny", "polars", "plotnine"):
        assert re.search(rf"^{name}==", text, re.M), name


def test_the_container_settings_are_the_zip_settings_with_the_container_folders(container_stage, source_stage):
    mine = yaml.safe_load((container_stage / "sparmvet_settings.yaml").read_text(encoding="utf-8"))
    zip_ = yaml.safe_load((source_stage / "sparmvet_settings.yaml").read_text(encoding="utf-8"))
    for key in ("deployment_type", "default_app_features", "listed_data_analysis_recipes"):
        assert mine[key] == zip_[key], key
    assert mine["locations"]["user_data"] == "/sparmvet/my_data/" and mine["locations"]["data_analysis_recipes"] == "/sparmvet/recipes/"
    assert {k: v for k, v in mine["locations"].items() if k not in ("user_data", "data_analysis_recipes")} == {k: v for k, v in zip_["locations"].items() if k not in ("user_data", "data_analysis_recipes")}
    for recipe in mine["listed_data_analysis_recipes"]:
        assert (container_stage / "recipes" / f"{recipe}.yaml").is_file(), recipe


# ---- the Dockerfile -------------------------------------------------------------------------------------------------------------------------------------------------

def test_the_dockerfile_pins_its_base_by_digest_and_runs_as_a_user_who_is_not_root():
    assert re.search(r"^FROM python:3\.14-slim@sha256:[0-9a-f]{64}$", DOCKERFILE, re.M)
    assert re.search(r"^USER 10001:10001$", DOCKERFILE, re.M)
    assert re.search(r'^ENTRYPOINT \["python", "/sparmvet/app/container_start\.py"\]$', DOCKERFILE, re.M)
    assert "--require-hashes" in DOCKERFILE and "--only-binary" in DOCKERFILE


def test_the_dockerfile_copies_only_the_build_context_and_names_no_file_of_the_repository():
    copies = re.findall(r"^COPY (.+)$", DOCKERFILE, re.M)
    assert copies == ["requirements.txt /tmp/requirements.txt", ". /sparmvet/app"], copies
    for stale in ("generator_utils", "viz_gallery", "libs/", "pip install .", "apt-get", "texlive", "quarto", "PYTHONPATH"):
        assert stale not in "\n".join(l for l in DOCKERFILE.splitlines() if not l.lstrip().startswith("#")), f"the Dockerfile still mentions {stale}"


def test_the_dockerfile_holds_no_secret_and_no_path_of_a_machine():
    code = "\n".join(line for line in DOCKERFILE.splitlines() if not line.lstrip().startswith("#"))
    assert not re.search(r"(?i)(password|secret|token|api[_-]?key)\s*=", code)
    assert str(Path.home()) not in DOCKERFILE and "/home/" not in code


def test_the_image_has_a_context_only_the_profile_can_fill():
    ignore = (ROOT / ".dockerignore").read_text(encoding="utf-8")
    active = [l for l in ignore.splitlines() if l and not l.startswith("#")]
    assert active == ["*"], "a build from the root of the repository must send nothing (no USER_DIRECTORY, no .git, no tmpAI)"


def test_the_profile_gives_the_container_its_own_files_by_flavour(profile):
    named = {i["dest"]: i for i in profile["file"] if i.get("flavour") == "container"}
    assert set(named) == {"sparmvet_settings.yaml", "container_start.py", "Dockerfile"}
    assert named["Dockerfile"]["src"] == "assets/containers/Dockerfile"
    assert build.ships_in({"flavour": ["full", "source"]}, "source") and not build.ships_in({"flavour": ["full", "source"]}, "container")
    assert build.ships_in({}, "container") and build.ships_in({"flavour": "container"}, "container") and not build.ships_in({"flavour": "container"}, "full")


# ---- which settings, which folders ------------------------------------------------------------------------------------------------------------------------------

def test_the_settings_named_by_the_environment_win_then_the_mounted_file_then_the_default(tmp_path):
    named = tmp_path / "mine.yaml"
    named.write_text("locations: {}\n")
    mounted = tmp_path / "mounted.yaml"
    mounted.write_text("locations: {}\n")
    default = tmp_path / "default.yaml"
    assert cstart.choose_settings({"SPARMVET_DEPLOYMENT": str(named)}, mounted, default)[0] == named
    assert cstart.choose_settings({}, mounted, default)[0] == mounted
    chosen, why = cstart.choose_settings({}, tmp_path / "nothing.yaml", default)
    assert chosen == default and "built into the image" in why


def test_a_named_settings_file_that_is_not_in_the_container_is_said_in_plain_words(tmp_path):
    with pytest.raises(cstart.StartError, match="Mount your settings file"):
        cstart.choose_settings({"SPARMVET_DEPLOYMENT": str(tmp_path / "gone.yaml")}, tmp_path / "m.yaml", tmp_path / "d.yaml")


def test_missing_demo_recipe_files_are_added_and_existing_files_are_never_overwritten(tmp_path):
    shipped = tmp_path / "shipped"
    (shipped / "r").mkdir(parents=True)
    (shipped / "r" / "part.yaml").write_text("a: 1\n")
    (shipped / "r.yaml").write_text("id: r\n")
    empty = tmp_path / "empty"
    empty.mkdir()
    assert cstart.seed_recipes(shipped, empty) == ["r", "r.yaml"]
    assert (empty / "r" / "part.yaml").read_text() == "a: 1\n" and (empty / "r.yaml").is_file()
    assert cstart.seed_recipes(shipped, empty) is None, "the second start finds recipes and copies nothing"
    mine = tmp_path / "mine"
    mine.mkdir()
    (mine / "my_recipe.yaml").write_text("id: mine\n")
    assert cstart.seed_recipes(shipped, mine) == ["r", "r.yaml"] and sorted(p.name for p in mine.iterdir()) == ["my_recipe.yaml", "r", "r.yaml"], "the user's own recipe stays, the missing demo files are added"
    old = tmp_path / "old_image"
    (old / "r").mkdir(parents=True)
    (old / "r.yaml").write_text("id: r\nedited: true\n")
    assert cstart.seed_recipes(shipped, old) is None or "r.yaml" not in cstart.seed_recipes(shipped, old)
    assert (old / "r.yaml").read_text() == "id: r\nedited: true\n", "an edited recipe is never overwritten"
    older = tmp_path / "older_image"
    older.mkdir()
    (older / "r.yaml").write_text("id: r\nedited: true\n")
    assert cstart.seed_recipes(shipped, older) == ["r"] and (older / "r.yaml").read_text() == "id: r\nedited: true\n" and (older / "r" / "part.yaml").is_file()
    missing = tmp_path / "new" / "deeper"
    assert cstart.seed_recipes(shipped, missing) == ["r", "r.yaml"] and (missing / "r.yaml").is_file()
    assert cstart.seed_recipes(shipped, shipped) is None, "the shipped folder is never copied onto itself"


def test_a_recipes_folder_that_cannot_be_filled_is_said_in_plain_words(tmp_path):
    shipped = tmp_path / "shipped"
    shipped.mkdir()
    (shipped / "r.yaml").write_text("id: r\n")
    blocker = tmp_path / "a_file"
    blocker.write_text("x")
    with pytest.raises(cstart.StartError, match="keep-id:uid=10001"):
        cstart.seed_recipes(shipped, blocker / "recipes")


MOUNTINFO = ("22 1 0:21 / / rw - overlay overlay rw\n"
             "30 22 8:2 /home/u/my_data /sparmvet/my_data rw,relatime - ext4 /dev/sda2 rw\n"
             "31 22 8:2 /home/u/my\\040recipes /sparmvet/my\\040recipes ro - ext4 /dev/sda2 rw\n"
             "32 22 0:25 / /proc rw - proc proc rw\n")


def test_the_mount_points_are_read_from_the_mount_table_including_spaces():
    points = cstart.mount_points(MOUNTINFO)
    assert {"/", "/sparmvet/my_data", "/sparmvet/my recipes", "/proc"} <= points
    assert cstart.is_kept_outside(Path("/sparmvet/my_data"), points) is True
    assert cstart.is_kept_outside(Path("/sparmvet/my_data/sessions"), points) is True, "a folder inside a mounted folder is outside the container too"
    assert cstart.is_kept_outside(Path("/sparmvet/recipes"), points) is False, "the root of the container is not a mount that keeps files"
    assert cstart.is_kept_outside(Path("/sparmvet/my_dataset"), points) is False, "a name that only starts like a mount point"
    assert cstart.is_kept_outside(Path("/x"), None) is None


def test_the_start_text_says_address_stop_folders_and_whether_they_are_kept():
    locations = {"user_data": Path("/sparmvet/my_data"), "data_analysis_recipes": Path("/sparmvet/recipes")}
    text = cstart.container_banner(8000, locations, "the settings built into the image", ["a.yaml", "a.data.yaml", "a"], cstart.mount_points(MOUNTINFO), "(release 1)")
    assert "http://127.0.0.1:8000" in text and "0.0.0.0:8000" in text and "docker stop" in text and "Ctrl+C" in text
    assert "/sparmvet/my_data   (kept outside the container" in text
    assert "/sparmvet/recipes   (NOT mounted" in text and "LOST when the container is removed" in text and "-v <a folder of your computer>:/sparmvet/recipes" in text
    assert "that were missing in your recipes folder were added: a.yaml, a.data.yaml, a." in text and "(release 1)" in text
    assert "not known here" in cstart.container_banner(8000, locations, "s", None, None)


def test_the_start_in_a_staged_copy_with_mounted_style_folders(container_stage, tmp_path):
    """The real entry point with --check, in a copy of the staged files, with settings that name folders outside the copy: the empty recipes folder is filled, the data folder is made, the text is printed."""
    work = tmp_path / "app"
    shutil.copytree(container_stage, work)
    mine = tmp_path / "mine"
    settings = mine / "s.yaml"
    mine.mkdir()
    settings.write_text(yaml.safe_dump({"deployment_type": "filesystem", "default_app_features": "release", "listed_data_analysis_recipes": ["1_test_data_ST22_dummy"],
                                        "locations": {"user_data": str(tmp_path / "my_data"), "data_analysis_recipes": str(tmp_path / "recipes"), "raw_data": "example_data/", "gallery": "assets/gallery_data/"}}))
    env = {**os.environ, "PYTHONUTF8": "1", "SPARMVET_DEPLOYMENT": str(settings)}
    result = subprocess.run([sys.executable, str(work / "container_start.py"), "--check"], capture_output=True, text=True, timeout=120, env=env, cwd=tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / "my_data").is_dir() and (tmp_path / "recipes" / "1_test_data_ST22_dummy.yaml").is_file()
    assert "0.0.0.0:8000" in result.stdout and str(tmp_path / "my_data") in result.stdout and "your file, named by SPARMVET_DEPLOYMENT" in result.stdout
    again = subprocess.run([sys.executable, str(work / "container_start.py"), "--check"], capture_output=True, text=True, timeout=120, env=env, cwd=tmp_path)
    assert "were missing in your recipes folder were added" not in again.stdout, "the second start finds the recipes and adds nothing"


def test_an_unwritable_data_folder_tells_how_to_run_the_container(tmp_path):
    blocker = tmp_path / "a_file"
    blocker.write_text("x")
    message = launch.check_writable(blocker / "inside", cstart.RUN_ADVICE)
    assert message and "--userns=keep-id:uid=10001,gid=10001" in message and ":Z" in message and "--user $(id -u):$(id -g)" in message and "sparmvet_settings.yaml" not in message
    assert "sparmvet_settings.yaml" in launch.check_writable(blocker / "inside"), "the zip keeps its own advice"


# ---- the build script, container flavour; the smoke script and the guide -----------------------------------------------------------------------------------------

def _args(**changes):
    import argparse
    base = dict(platform=None, flavour="container", profile=build.DEFAULT_PROFILE, out=None, docs="none", docs_site=None, no_precompile=True, keep_stage=False, image=None, engine=None)
    base.update(changes)
    return argparse.Namespace(**base)


def test_the_container_build_without_an_image_lays_out_the_context_and_builds_no_zip(tmp_path):
    stage = build.build(_args(out=tmp_path))
    assert stage.name == "sparmvet-demo" and (stage / "Dockerfile").is_file() and (stage / "requirements.txt").is_file() and (stage / "container_start.py").is_file()
    assert "the pinned base image of the Dockerfile" in (stage / "VERSION.txt").read_text() and "linux container" in (stage / "VERSION.txt").read_text()
    assert not list(tmp_path.glob("*.zip")), "the container flavour makes no zip"
    assert not (stage / "python").exists() and not (stage / "start.sh").exists() and not (stage / "uv.lock").exists()


def test_building_an_image_without_podman_or_docker_is_a_plain_error(tmp_path, monkeypatch):
    monkeypatch.setattr(build.shutil, "which", lambda name: None)
    with pytest.raises(build.BuildError, match="Neither podman nor docker"):
        build.find_engine(None)
    with pytest.raises(build.BuildError, match="docker is not on the PATH"):
        build.find_engine("docker")
    with pytest.raises(build.BuildError, match="cannot be built"):
        build.build(_args(out=tmp_path, image="x:y"))


def test_a_failed_image_build_is_a_plain_error_and_keeps_the_context(tmp_path, monkeypatch):
    monkeypatch.setattr(build.shutil, "which", lambda name: "/bin/true")
    monkeypatch.setattr(build.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(subprocess.CalledProcessError(125, a[0])))
    stage = tmp_path / "ctx" / "sparmvet-demo"
    stage.mkdir(parents=True)
    with pytest.raises(build.BuildError, match="build` failed"):
        build.build_image(stage, _args(image="x:y", engine="podman"), "0.1.0", "abc")
    assert stage.is_dir()


def test_the_guide_gives_the_commands_the_smoke_test_runs():
    """The commands a tester copies and the ones the smoke test runs name the same options; the guide warns about Docker Desktop and says why the port is on 127.0.0.1."""
    guide = (ROOT / "docs" / "deployment" / "_tester_guide.md").read_text(encoding="utf-8")
    smoke = _load("smoke_release_image_for_test", ROOT / "assets" / "scripts" / "smoke_release_image.py") if _importable_smoke() else None
    for needed in ("-p 127.0.0.1:8000:8000", "/sparmvet/my_data", "/sparmvet/recipes", "--userns=keep-id:uid=10001,gid=10001", "--user \"$(id -u):$(id -g)\"", ":Z", "Docker Desktop on Windows needs administrator rights",
                   "SPARMVET_DEPLOYMENT", "lost when the container is removed", "docker load -i"):
        assert needed in guide, needed
    assert "127.0.0.1:{port}:8000" in (ROOT / "assets" / "scripts" / "smoke_release_image.py").read_text(encoding="utf-8")
    if smoke is not None:
        assert smoke.user_options("podman") == ["--userns=keep-id:uid=10001,gid=10001"]


def _importable_smoke() -> bool:
    """The smoke script imports the zip's smoke script by name; its folder must be on the import path for that (it is when the script runs). The test loads the zip's one first."""
    _load("smoke_portable_release", ROOT / "assets" / "scripts" / "smoke_portable_release.py")
    return True


def test_the_smoke_script_refuses_a_start_text_that_lacks_what_the_guide_promises():
    smoke = _load("smoke_release_image_checks", ROOT / "assets" / "scripts" / "smoke_release_image.py") if _importable_smoke() else None
    text = cstart.container_banner(8000, {"user_data": Path("/sparmvet/my_data"), "data_analysis_recipes": Path("/sparmvet/recipes")}, "s", None, {"/sparmvet/my_data"})
    smoke.check_banner(text, "kept outside the container", "NOT mounted", "0.0.0.0:8000")
    with pytest.raises(smoke.SmokeError, match="lacks"):
        smoke.check_banner(text, "a sentence the container does not say")
