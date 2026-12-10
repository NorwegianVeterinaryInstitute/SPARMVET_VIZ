"""The folders, the address and the port that an environment variable may set, and where each value came from (D-1096, D-1101; slice CONTAINER-PATHS-1).

A person who runs the app in a container, on a server or as a Galaxy tool cannot always edit a settings file. So the folders the release needs, and the address and the
port it listens on, can be set by environment variables:

| variable                | sets                                                | the settings file key                |
|-------------------------|-----------------------------------------------------|--------------------------------------|
| SPARMVET_USER_DATA      | the folder everything the app stores is kept in     | locations.user_data                  |
| SPARMVET_RECIPES_DIR    | the folder of the recipes (must be writable)        | locations.data_analysis_recipes      |
| SPARMVET_GALLERY_DIR    | the folder of the Gallery examples (optional)       | locations.gallery                    |
| SPARMVET_HOST           | the address the app listens on                      | (none: an option of the start)       |
| SPARMVET_PORT           | the port the app listens on (0 = the first free one)| (none: an option of the start)       |

Rules (all decided by Eve, 2026-12-07):
  - An environment variable wins over the settings file (D-1096). An option written on the command line of the start (`--host`, `--port`) wins over the variable: it is the
    most explicit thing the person typed (the builder's reading; the decision names only the settings file).
  - An empty variable counts as not set (the rule of SPARMVET_PIPELINE_DATA).
  - The app says at the start where each value came from: the variable, the settings file or the default (D-1096). `origin_lines` writes those lines.
  - A deployment may LOCK a folder: `locked_locations: [gallery]` in its settings file. The variable of a locked folder is then refused with a plain sentence, never ignored
    (D-1101). The lock is a list of keys of the table above.
  - The overrides are applied before the connector resolves the paths, so that the checks "this folder exists" run on the final paths (D-1101: "so the existence checks use the
    final paths"; applying them after the connector's own check would fail on a settings value that the variable replaces).
  - A path set by a variable may use `~` and `${VAR}` and a relative one is relative to the folder the app runs from (as the paths of the settings file).

Pure: stdlib and utils.path_expansion. Headless, no Shiny.
Consumed by: app/src/bootloader.py (the app itself), release/launch.py and release/container_start.py (the start: writable checks, the start text), app/tests/test_location_overrides.py.
If deleted: only the settings file can set a folder, and the container cannot be pointed at a mounted folder without mounting a settings file.

# @deps
# provides: constant:LOCATION_VARIABLES, constant:HOST_VARIABLE, constant:PORT_VARIABLE, constant:LOCK_KEY, class:LocationOverrideError, class:Applied, function:apply_to_locations, function:origin_lines, function:resolve_host_port
# consumes: libs/utils/src/utils/path_expansion.py
# consumed_by: app/src/bootloader.py, release/launch.py, release/container_start.py, app/tests/test_location_overrides.py
# doc: .claude/knowledge/decision_ledger.md (D-1096, D-1101, D-1098)
# @end_deps
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Tuple

from utils.path_expansion import expand_path

LOCATION_VARIABLES: Dict[str, str] = {
    "user_data": "SPARMVET_USER_DATA",
    "data_analysis_recipes": "SPARMVET_RECIPES_DIR",
    "gallery": "SPARMVET_GALLERY_DIR",
}
HOST_VARIABLE = "SPARMVET_HOST"
PORT_VARIABLE = "SPARMVET_PORT"
LOCK_KEY = "locked_locations"

FROM_VARIABLE = "environment variable {name}"
FROM_OPTION = "option {name} of the start"
FROM_DEFAULT = "default"


class LocationOverrideError(Exception):
    """A plain-words reason a variable or the lock cannot be used. The text says what to do."""


@dataclass
class Applied:
    """The locations after the variables, and for each folder, the address and the port where the value came from."""
    locations: Dict[str, str] = field(default_factory=dict)       # the values as text, ready to be resolved like the settings file's
    origins: Dict[str, str] = field(default_factory=dict)         # key -> "environment variable SPARMVET_USER_DATA" or the label of the settings file


def _clean(value) -> Optional[str]:
    """The text of an environment variable, or None when it is not set or empty."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def read_locked(settings: Mapping, where: str) -> List[str]:
    """The keys the settings file locks (`locked_locations`), checked: a list of keys of LOCATION_VARIABLES. A wrong form is refused in plain words."""
    value = settings.get(LOCK_KEY)
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise LocationOverrideError(f"{LOCK_KEY} in {where} must be a list of folder names, for example {LOCK_KEY}: [gallery]; it is {value!r}. "
                                    f"The folders that can be locked are: {', '.join(LOCATION_VARIABLES)}.")
    unknown = [item for item in value if item not in LOCATION_VARIABLES]
    if unknown:
        raise LocationOverrideError(f"{LOCK_KEY} in {where} names {', '.join(unknown)}, which is not a folder that an environment variable can set. "
                                    f"Write one or more of: {', '.join(LOCATION_VARIABLES)}.")
    return list(value)


def _expand(key: str, variable: str, text: str) -> str:
    """`~` and `${VAR}` in the value of a variable; an unset ${VAR} is a plain error that names it (never a folder called "${VAR}")."""
    expanded, missing = expand_path(text)
    if missing:
        raise LocationOverrideError(f"The environment variable {variable} (the folder {key}) uses {', '.join(sorted(set(missing)))}, which is not set. "
                                    f"Write the full path in {variable}, or set the variable it names.")
    return expanded


def apply_to_locations(locations: Mapping, settings_origin: str, environ: Mapping, locked: Optional[List[str]] = None,
                       base: Optional[Path] = None) -> Applied:
    """The folders the app uses: each key of `locations` (the settings file's), replaced by its variable when that is set.

    `settings_origin` is how the start text names the settings file ("settings file /sparmvet/app/sparmvet_settings.yaml"); `base` is what a relative path of a variable is relative
    to (default: the folder the app runs from). A variable of a locked folder, or one whose key the settings file does not have, is refused with a plain sentence."""
    base = Path(base) if base is not None else Path.cwd()
    locked = list(locked or [])
    result = Applied(locations=dict(locations), origins={key: settings_origin for key in locations})
    for key, variable in LOCATION_VARIABLES.items():
        text = _clean((environ or {}).get(variable))
        if text is None:
            continue
        if key in locked:
            raise LocationOverrideError(f"The environment variable {variable} is set to {text}, but this deployment locks the folder {key} ({LOCK_KEY} in its settings file), "
                                        f"so it cannot be changed. Unset {variable}, or ask the person who runs the deployment to remove {key} from {LOCK_KEY}.")
        path = Path(_expand(key, variable, text))
        if not path.is_absolute():
            path = base / path
        result.locations[key] = str(path)
        result.origins[key] = FROM_VARIABLE.format(name=variable)
    return result


def parse_port(text, source: str) -> int:
    """A port number from 0 to 65535 (0 is the first free one); a plain error otherwise."""
    try:
        port = int(str(text).strip())
    except ValueError:
        raise LocationOverrideError(f"The port {text!r} ({source}) is not a number. Write a whole number from 0 to 65535 (0 is the first free port from 8000).") from None
    if not 0 <= port <= 65535:
        raise LocationOverrideError(f"The port {port} ({source}) is not between 0 and 65535.")
    return port


def resolve_host_port(option_host: Optional[str], option_port: Optional[int], environ: Mapping, default_host: str, default_port: int) -> Tuple[str, str, int, str]:
    """(host, where the host came from, port, where the port came from): an option of the start, else the variable, else the default."""
    if option_host:
        host, host_from = option_host, FROM_OPTION.format(name="--host")
    elif _clean((environ or {}).get(HOST_VARIABLE)):
        host, host_from = _clean(environ[HOST_VARIABLE]), FROM_VARIABLE.format(name=HOST_VARIABLE)
    else:
        host, host_from = default_host, FROM_DEFAULT
    if option_port is not None:
        port, port_from = option_port, FROM_OPTION.format(name="--port")
    elif _clean((environ or {}).get(PORT_VARIABLE)):
        port, port_from = parse_port(environ[PORT_VARIABLE], f"environment variable {PORT_VARIABLE}"), FROM_VARIABLE.format(name=PORT_VARIABLE)
    else:
        port, port_from = default_port, FROM_DEFAULT
    return host, host_from, port, port_from


def origin_lines(applied: Applied, host: str, host_from: str, port, port_from: str, final: Optional[Mapping[str, Path]] = None, indent: str = "  ") -> List[str]:
    """The lines of the start text that say where each value came from. `final` gives the folders as full paths when they differ from the text of the settings."""
    lines = []
    names = {"user_data": "Your data, sessions, exports", "data_analysis_recipes": "Your recipes", "gallery": "The Gallery examples"}
    for key in LOCATION_VARIABLES:
        if key not in applied.locations:
            continue
        value = (final or {}).get(key, applied.locations[key])
        lines.append(f"{indent}{names[key]:<30} {value}   (from the {applied.origins.get(key, FROM_DEFAULT)})")
    lines.append(f"{indent}{'The address it listens on':<30} {host}   (from the {host_from})")
    lines.append(f"{indent}{'The port it listens on':<30} {port}   (from the {port_from})")
    return lines
