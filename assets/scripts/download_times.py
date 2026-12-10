"""Time every download of the uv way, with the release's own download code (D-1119), and say how fast the second source (our GitHub release) gives up.

Run it from a release folder (the full or the source zip, unpacked) with the Python of that release, or give `--release-folder`. For each pinned file of the platform (Quarto, TinyTeX,
the TeX packages, the headless browser, its system libraries on Linux, the font on Linux) it prints one line: OK or FAIL, the seconds, and the file. The files go to a temporary folder
that is not removed (it is printed). A pinned file that does not match its hash is a FAIL, exactly as at the first start. Needs the internet. Used by assets/scripts/sandbox_windows.py
(scenario dltime) and by the Linux sandbox tests.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release-folder", type=Path, default=Path("."), help="the folder that holds quarto.toml, tinytex.toml, chromium.toml and quarto_install.py (default: the current folder)")
    parser.add_argument("--platform", choices=("windows", "linux"), default="windows", help="the platform whose pinned files are timed (default: windows)")
    args = parser.parse_args()
    folder = args.release_folder.resolve()
    sys.path.insert(0, str(folder))
    import chromium_install as c
    import quarto_install as q
    import tinytex_install as t
    platform = args.platform
    log: list[str] = []

    def timed(label, fn):
        start = time.time()
        try:
            result = fn()
            log.append("OK %6.1fs %s" % (time.time() - start, label))
            return result
        except Exception as error:      # every failure of a download is a line of the report, never a stop
            log.append("FAIL %6.1fs %s: %s" % (time.time() - start, label, str(error)[:300]))

    def wrap(download):
        def inner(url, target):
            start = time.time()
            download(url, target)
            log.append("   %6.1fs %s (%d KB)" % (time.time() - start, url, target.stat().st_size // 1024 if target.exists() else -1))
        return inner

    cache = Path(tempfile.mkdtemp(prefix="dl_"))
    print("methods:", [m.__name__ for m in q.download_methods(platform)])
    print("downloads in:", cache)
    timed(f"quarto {platform}", lambda: q.fetch_archive(q.load_pin(folder / "quarto.toml"), platform, cache / "q", wrap(q._http_get_to)))
    tp = t.load_pin(folder / "tinytex.toml")
    timed(f"tinytex {platform}", lambda: t.fetch_archive(tp, platform, cache / "t", wrap(q._http_get_to)))
    for package in t.extra_packages(tp):
        timed("tinytex package " + package["name"], lambda package=package: t.fetch_extra(package, cache / "tx", wrap(q._http_get_to)))
    cp = c.load_pin(folder / "chromium.toml")
    timed(f"chromium {platform}", lambda: c.fetch_archive(cp, platform, cache / "c", wrap(q._http_get_to)))
    fonts = c.fonts_pin(cp, platform) if hasattr(c, "fonts_pin") else None
    if fonts:
        (cache / "f").mkdir(parents=True, exist_ok=True)
        timed("font " + fonts["name"], lambda: q.fetch_verified(q.sources_of(fonts["url"], fonts.get("mirror")), cache / "f" / fonts["file"], lambda path: c._verify_fonts(path, fonts),
                                                                c.ChromiumError, "The font of the diagrams", wrap(q._http_get_to), c.PIN_NAME))
    archive = q.archive_for(q.load_pin(folder / "quarto.toml"), platform)
    print("sources of quarto:", archive["sources"])
    second = archive["sources"][1] if len(archive["sources"]) > 1 else None
    if second:
        windows = platform == "windows"
        start = time.time()
        result = subprocess.run(["curl.exe" if windows else "curl", "-s", "-o", "NUL" if windows else "/dev/null", "-L", "-w", "%{http_code}", "--max-time", "60", second], capture_output=True, text=True)
        log.append("mirror (second source) curl: HTTP %s in %.1fs  %s" % (result.stdout, time.time() - start, second))
        start = time.time()
        try:
            q._http_get_to(second, cache / "m.bin")
            log.append("mirror via _http_get_to: unexpectedly OK")
        except Exception as error:
            log.append("mirror via _http_get_to: failed in %.1fs: %s" % (time.time() - start, str(error)[:400]))
    print("\n".join(log))
    return 1 if any(line.startswith("FAIL") for line in log) else 0


if __name__ == "__main__":
    raise SystemExit(main())
