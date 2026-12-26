"""The downloads for a machine without Python (package 130): one zip for Windows and one for
the Mac, each carrying its own Python, the game's dependencies and the game, and ONE thing
to open at its top (`FreeSail.cmd`, `FreeSail.command`) beside a "start here" page.

    python tools/bundle.py windows --name NAME [--out DIR] [--cache DIR]
    python tools/bundle.py mac     --name NAME [--out DIR] [--cache DIR]
    python tools/bundle.py files                  # the game's files a download ships
    python tools/bundle.py lock                   # resolve the three lock files again

What each download holds, and why (docs/design/Report-Package130.md):

- **The game**, by a rule and not a list (`game_files`): every file git tracks under
  `freesail/`, `client/`, `data/` and `docs/primer/`, and `README.md`, `LICENSE` beside it
  and `docs/agents/ConsentBrief.md`. That is what the game opens when it runs, measured by
  Python's audit hook (tests/test_downloads.py, truth 7-800, holds it so: a file the game
  opens that the rule leaves out fails that test). With it, `docs/references/licences/`:
  the texts of the licences of the sources the chart's manifest names, by those paths, or
  notes of what binds, which the harbour's credits tab points to (the lead's nudge 241).
  Not the owner's consent records (`docs/agents/consent/`), the tests, the tools or the rest
  of the documents.
- **A Python of its own**, every byte pinned by version and checksum (`INTERPRETERS`):
  python.org's embeddable CPython for Windows; for the Mac, python-build-standalone's
  relocatable CPython for Apple silicon and for Intel, both in one download (python.org
  builds no relocatable Python for macOS).
- **The dependencies**: the game's base, its `server` extra and its `agents` extra (never
  `dev`), from the lock files in `tools/bundle/locks/` (one per platform, every artifact's
  sha256 in it), installed with pip's `--require-hashes --no-deps --only-binary=:all:` for
  the download's platform, whatever machine builds it.
- **The licences** of everything third-party it carries, in `licences/`.

Nothing in a download reads the machine's own Python: on Windows the interpreter's
`python311._pth` names the only places it imports from (which also makes it ignore
`PYTHONPATH`, `PYTHONHOME` and the registry), and both launchers run it by its own path with
`-I` (no user site, no environment) and `-B` (nothing written beside the code).

The zip is deterministic in what it holds: its entries sorted, each dated by the commit
built, its mode kept (the Mac's launcher and interpreter executable), the tiles and other
compressed files stored and the rest deflated. Each system's unpacking makes ONE folder
with the launcher at its top: the Mac's zip holds that folder, and Windows' holds its
contents, since "Extract All" itself makes a folder of the zip's name.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "tools" / "bundle"
LOCKS = HERE / "locks"

# ---------------------------------------------------------------------------
# What ships of the game
# ---------------------------------------------------------------------------

# docs/references/licences: the licences' own texts of the sources the chart's manifest names,
# or notes of what binds, where it (`licence_text`) and the credits tab say they are (nudge 241)
GAME_DIRS = ("freesail", "client", "data", "docs/primer", "docs/references/licences")
# LICENSE: the game's own licence and its notice, beside the README (the PolyForm Noncommercial
# License 1.0.0, by the owner's word; the lead's nudge 243)
GAME_FILES = ("README.md", "LICENSE", "docs/agents/ConsentBrief.md")
# Never shipped, whatever git tracks under the folders above (none is today): the bytes a
# Python writes beside its code, and a Mac's folder notes.
NEVER = ("__pycache__", ".DS_Store")


def _shipped(rel: str) -> bool:
    parts = rel.split("/")
    if any(p in NEVER for p in parts) or rel.endswith((".pyc", ".pyo")):
        return False
    return rel in GAME_FILES or any(rel == d or rel.startswith(d + "/") for d in GAME_DIRS)


def game_files(root: Path = ROOT, strict: bool = False) -> list[str]:
    """The game's files a download ships, as paths relative to the repository with `/`,
    sorted: every file git tracks under `GAME_DIRS` and the files `GAME_FILES` name. From a
    copy that is not a git checkout (a gate's zip), every file under them, unless `strict`
    (a build), which refuses: a build is made from a checkout, and only of what git tracks."""
    root = Path(root)
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--", *GAME_DIRS, *GAME_FILES],
            cwd=root,
            capture_output=True,
            check=True,
        ).stdout
        names = [n.decode("utf-8") for n in out.split(b"\0") if n]
    except (OSError, subprocess.CalledProcessError) as e:
        if strict:
            raise SystemExit(
                f"git cannot list the game's files here ({e}); a build is made from a git checkout."
            ) from None
        names = [f for f in GAME_FILES if (root / f).is_file()]
        for d in GAME_DIRS:
            for p in (root / d).rglob("*"):
                if p.is_file():
                    names.append(p.relative_to(root).as_posix())
    return sorted({n for n in names if _shipped(n) and (root / n).is_file()})


# ---------------------------------------------------------------------------
# The pinned third parties
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Pin:
    """A download from its maker's own published place, by version and sha256."""

    what: str
    version: str
    url: str
    sha256: str
    licence: str  # where its licence text lies in the download, said in licences/README.txt

    @property
    def filename(self) -> str:
        return self.url.rsplit("/", 1)[1].replace("%2B", "+")


PBS = "https://github.com/astral-sh/python-build-standalone/releases/download/20260718/"
INTERPRETERS = {
    # python.org's embeddable package: 3.11.9 is the last 3.11 python.org built for Windows
    "windows": Pin(
        "CPython, python.org's embeddable package for Windows (64-bit)",
        "3.11.9",
        "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip",
        "009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b",
        "licences/python/LICENSE.txt",
    ),
    # python-build-standalone (the relocatable CPython builds that uv installs), release
    # 20260718, its sha256 from that release's SHA256SUMS
    "arm64": Pin(
        "CPython, python-build-standalone's relocatable build for macOS on Apple silicon",
        "3.11.15+20260718",
        PBS + "cpython-3.11.15%2B20260718-aarch64-apple-darwin-install_only_stripped.tar.gz",
        "b21dbc3f3e01932fcc3f0f4c51e5a7ef61888cb454d23eee6e8207c6f52d0b04",
        "licences/python/ (LICENSE.cpython.txt and the libraries it is built with)",
    ),
    "x86_64": Pin(
        "CPython, python-build-standalone's relocatable build for macOS on Intel",
        "3.11.15+20260718",
        PBS + "cpython-3.11.15%2B20260718-x86_64-apple-darwin-install_only_stripped.tar.gz",
        "8ca3906ed23f4a8ab4ff8f02d61b15ecf62e6fa8b312cd59d1692df34e834a65",
        "licences/python/ (LICENSE.cpython.txt and the libraries it is built with)",
    ),
}

# The lock file of each interpreter's dependencies, and the platform pip installs them for
# (pip widens a macOS tag to the older ones it accepts: 12 is the oldest macOS the download
# promises, and the arm64 wheels say 11).
LOCK_FILES = {
    "windows": "windows-x86_64.txt",
    "arm64": "macos-arm64.txt",
    "x86_64": "macos-x86_64.txt",
}
PIP_PLATFORMS = {
    "windows": "win_amd64",
    "arm64": "macosx_12_0_arm64",
    "x86_64": "macosx_12_0_x86_64",
}
# uv's names of the same platforms, for `lock`
UV_PLATFORMS = {
    "windows": "x86_64-pc-windows-msvc",
    "arm64": "aarch64-apple-darwin",
    "x86_64": "x86_64-apple-darwin",
}
# The extras a download carries beside the game's base (pyproject.toml): never `dev`.
EXTRAS = ("server", "agents")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(pin: Pin, cache: Path) -> Path:
    """The pinned file, from the cache when it is there with the right checksum, else from
    its maker's place; refused unless its sha256 is the pinned one."""
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / pin.filename
    if path.is_file() and sha256_of(path) == pin.sha256:
        return path
    part = path.with_name(path.name + ".part")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(pin.url, timeout=120) as r, open(part, "wb") as f:
                shutil.copyfileobj(r, f)
            break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** (attempt + 1))
    got = sha256_of(part)
    if got != pin.sha256:
        part.unlink()
        raise SystemExit(f"{pin.url}: sha256 {got}, pinned {pin.sha256}; refused.")
    part.replace(path)
    return path


def install_dependencies(which: str, target: Path) -> None:
    """The lock file's dependencies into `target`, for the download's platform, each wheel
    checked against its hash; no build from a source, no script, nothing compiled."""
    lock = LOCKS / LOCK_FILES[which]
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--quiet",
            "--disable-pip-version-check",
            "--no-input",
            "--isolated",
            "--target",
            str(target),
            "--no-deps",
            "--require-hashes",
            "--only-binary=:all:",
            "--no-compile",
            "--platform",
            PIP_PLATFORMS[which],
            "--python-version",
            "3.11",
            "--implementation",
            "cp",
            "-r",
            str(lock),
        ],
        check=True,
    )
    # pip's console scripts name the build machine's Python; the download runs none of them
    shutil.rmtree(target / "bin", ignore_errors=True)


def dependency_licences(site: Path, into: Path) -> list[str]:
    """Every installed distribution's licence files (its dist-info's `licenses/`, or the
    LICENSE, COPYING and NOTICE files beside its METADATA), copied to `into/<name>/`; the
    distributions' names and versions returned."""
    found: list[str] = []
    for info in sorted(site.glob("*.dist-info")):
        name = info.name[: -len(".dist-info")]
        dest = into / name
        files = (
            [p for p in (info / "licenses").rglob("*") if p.is_file()]
            if (info / "licenses").is_dir()
            else []
        )
        files += [
            p
            for p in info.iterdir()
            if p.is_file() and p.name.upper().startswith(("LICEN", "COPYING", "NOTICE", "AUTHORS"))
        ]
        for p in files:
            rel = p.relative_to(info / "licenses") if (info / "licenses") in p.parents else p.name
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, out)
        if not files:
            # the licence is named in the METADATA alone: that is kept
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(info / "METADATA", dest / "METADATA")
        found.append(name)
    return found


# ---------------------------------------------------------------------------
# Assembling a download
# ---------------------------------------------------------------------------


def commit_of(root: Path = ROOT) -> tuple[str, int]:
    """The commit built and its time (the zip's entries are dated by it), or none."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%H %ct"], cwd=root, capture_output=True, check=True
        ).stdout.decode()
        sha, ts = out.split()
        return sha, int(ts)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return "unknown", int(os.environ.get("SOURCE_DATE_EPOCH", "315532800"))


def _text(name: str, fill: dict[str, str], crlf: bool) -> bytes:
    text = (HERE / name).read_text(encoding="utf-8")
    for k, v in fill.items():
        text = text.replace("{{" + k + "}}", v)
    if "{{" in text:
        raise SystemExit(f"{name}: a placeholder is left unfilled.")
    if crlf:
        text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    return text.encode("utf-8")


# The mark of a download in the game's folder (freesail/agents/consent.py's DOWNLOAD_MARK):
# a game run from it keeps the consent records beside the player's settings, not in the
# folder a newer download replaces.
DOWNLOAD_MARK = "FROM-A-DOWNLOAD.txt"


def _through_a_link(root: Path, rel: str) -> bool:
    """Whether the file `rel` under `root`, or a folder on the way to it, is a symbolic link."""
    path = Path(root)
    for part in rel.split("/"):
        path = path / part
        if path.is_symlink():
            return True
    return False


def copy_game(top: Path, root: Path = ROOT, allow_changed: bool = False) -> int:
    """The game's files into `top/game/`, as the commit has them: refused when the files
    in the checkout differ from the commit (unless `allow_changed`, for a trial), so that a
    download said to be of a commit is that commit; and refused when one of them is a
    symbolic link, or lies in a linked folder, which would ship what it points at."""
    names = game_files(root, strict=True)
    changed = subprocess.run(
        ["git", "status", "--porcelain", "--", *GAME_DIRS, *GAME_FILES],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    if changed and not allow_changed:
        raise SystemExit(f"The game's files differ from the commit:\n{changed}\nCommit them first.")
    # a link would ship what it points at, wherever that is: none is tracked, and none may be
    linked = sorted(rel for rel in names if _through_a_link(root, rel))
    if linked:
        raise SystemExit(f"A symbolic link among the game's files, refused: {', '.join(linked)}")
    for rel in names:
        dest = top / "game" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, dest)
    (top / "game" / DOWNLOAD_MARK).write_bytes(
        b"This folder is FreeSail as a download carries it (package 130): the game keeps a\r\n"
        b"seated model's consent records beside your settings, not here.\r\n"
    )
    return len(names)


def licences_readme(
    top: Path, pins: list[Pin], dists: list[str], platform: str, where: str
) -> None:
    """LICENCES.txt at the top of the download: what it carries and where each licence is."""
    lines = [
        "The licences of what this download carries (FreeSail's package 130).",
        "They are in the folder licences/ beside this file, but the game's own and those of",
        "the sources named in the chart's manifest, which go with the game; where, for each:",
        "",
        "FreeSail itself: the game in game/, under the PolyForm Noncommercial License 1.0.0.",
        "Its terms and its notice are the file LICENSE beside the game's README, in game/.",
        "",
        "The sources of the game's chart and tides: each source in the chart's manifest,",
        "game/data/charts/manifest.yaml, has its licence named there, and each licence's",
        "text, or a note of what binds where the text is not kept, is in",
        "game/docs/references/licences/, where the manifest says it is. What the terms of",
        "the present-day pages behind some of its figures say is noted there too, with one",
        "list of every source whose terms do not grant the use, or are not clear",
        "(shown-and-carried.md).",
        "",
        "Also used for the tides, and not yet in that manifest: the mean sea levels of most of",
        "the Spanish tide gauges, and the datum of the chart's patch of the bay of Cadiz, are",
        "figures read from the reports of Puertos del Estado's REDMAR network (in October and",
        "November 2026); Puertos del Estado is named here as their source. Its published terms",
        "restrict the reuse of its content and data, and no leave has been asked for these",
        "figures. They are cited and kept, and Puertos del Estado is in that one list. Other",
        "figures of the tides come from other works, which the game's repository names where it",
        "uses them.",
        "",
        "Some of those are present-day pages whose own terms do not grant reuse, could not be",
        "read, or are not clear: eOceanic (seven tidal streams from the Start to Scilly, and",
        "three levels of the sea), visitMyHarbour (Carrick Road's stream), bateaux.com (the",
        "streams of the Chenal du Four and the Goulet de Brest), Ifremer (the Fromveur's stream",
        "and, through the park's report named below, the way the flood runs in the Rade de",
        "Brest), Figaro Nautisme (the Fromveur's stream), and the Government of Jersey (St",
        "Helier's mean sea level). The levels of the sea at Falmouth, Plymouth and St Mary's",
        "are read from eOceanic, which credits them to the UK Hydrographic Office; eOceanic's",
        "seven streams come from that office's tidal stream atlases. The sardine fishing of",
        "south Brittany is from the Musée de la Pêche, Concarneau, whose terms were not found.",
        "Only single facts were taken from them, such as a rate or a level. The game is free",
        "and not sold, and the use of them is to be resolved if it ever goes commercial.",
        "",
        "Two more are named here as their terms ask: the Parc naturel régional d'Armorique,",
        "whose report of 2014 gives the strength of the spring stream in the Rade de Brest; and",
        "the EPSG Dataset, owned by the International Association of Oil and Gas Producers",
        "(IOGP), which gives how far Portugal's chart datum lies below the Cascais datum.",
        "",
        "The game's weather: the share of days the wind blows from each quarter in the",
        "Channel, month by month, which it is checked against, is worked from: Mellado-Cano,",
        "Javier; Barriopedro, David; García-Herrera, Ricardo; Trigo, Ricardo M (2019):",
        "Monthly wind directional indices based on ships logbooks observations, WI, EI, SI",
        "and NI [datasets]. PANGAEA, https://doi.org/10.1594/PANGAEA.906066,",
        "https://doi.org/10.1594/PANGAEA.906063, https://doi.org/10.1594/PANGAEA.906065 and",
        "https://doi.org/10.1594/PANGAEA.906064, In supplement to: Mellado-Cano, J et al.",
        "(2020): New observational insights into the atmospheric circulation over the",
        "Euro-Atlantic sector since 1685. Climate Dynamics, 54(1-2), 823-841,",
        "https://doi.org/10.1007/s00382-019-05029-z; licensed under the Creative Commons",
        "Attribution 4.0 International licence (CC BY 4.0,",
        "https://creativecommons.org/licenses/by/4.0/); changed here: averaged by month, over",
        "1750 to 1854 for west and east winds and 1795 to 1815 for south and north.",
        "The licence's text is with the others, in game/docs/references/licences/.",
        "The days in each month with a gust of 31 and of 54 knots at Ushant, which its gales",
        "are checked against, are from: Météo-France, Fiche climatologique, Ouessant-Stiff",
        "(station 29155005), the edition of 6 June 2025, its winds of 1995 to 2020, taken as",
        "they stand under the Licence Ouverte 2.0. Météo-France's record of these sheets,",
        "https://www.data.gouv.fr/datasets/fiches-climatologiques, was last updated on 6",
        "December 2026. The two texts that say on what terms the sheet may be used contradict",
        "each other: the sheet's own foot forbids passing its figures on in any form without",
        "Météo-France's leave, and Météo-France's record of the same sheets gives them under",
        "that open licence. Both are kept, with the day each was read, in",
        "game/docs/references/licences/meteo-france-fiches.md.",
        "",
        "The Python it runs on:",
    ]
    for p in pins:
        lines += [f"  {p.what}, {p.version}", f"    from {p.url}", f"    sha256 {p.sha256}"]
        lines += [f"    licence: {p.licence}"]
    lines += [
        "",
        f"The libraries the game uses, for {platform}, each from the Python Package Index by",
        "version and sha256 (tools/bundle/locks/ in the game's repository). Each one's",
        f"licence files are in {where}, and in its own .dist-info folder",
        "beside the library itself:",
    ]
    lines += [f"  {d}" for d in dists]
    (top / "LICENCES.txt").write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))


def build_windows(
    name: str, out: Path, cache: Path, root: Path = ROOT, allow_changed: bool = False
) -> Path:
    pin = INTERPRETERS["windows"]
    sha, ts = commit_of(root)
    with tempfile.TemporaryDirectory() as tmp:
        top = Path(tmp) / f"FreeSail-{name}-windows"
        py = top / "python"
        py.mkdir(parents=True)
        with zipfile.ZipFile(fetch(pin, cache)) as z:
            z.extractall(py)
        # the only places the interpreter imports from: its own, the libraries and the game;
        # a ._pth also makes it ignore PYTHONPATH, PYTHONHOME and the registry. `import site`
        # runs the libraries' .pth files (pywin32's), the user's site being off by -I.
        (py / "python311._pth").write_bytes(
            b"python311.zip\r\n.\r\nLib\\site-packages\r\n..\\game\r\nimport site\r\n"
        )
        site = py / "Lib" / "site-packages"
        install_dependencies("windows", site)
        n = copy_game(top, root, allow_changed)
        fill = {"NAME": name, "COMMIT": sha[:12]}
        (top / "FreeSail.cmd").write_bytes(_text("FreeSail.cmd", fill, crlf=True))
        (top / "START HERE.txt").write_bytes(_text("START-HERE-windows.txt", fill, crlf=True))
        lic = top / "licences"
        (lic / "python").mkdir(parents=True)
        shutil.copyfile(py / "LICENSE.txt", lic / "python" / "LICENSE.txt")
        dists = dependency_licences(site, lic)
        licences_readme(top, [pin], dists, "Windows (64-bit)", "licences/<its name>/")
        # no folder inside the zip: Windows' "Extract All" makes one of the zip's own name,
        # and the launcher and this page lie at its top
        path = write_zip(top, out / f"FreeSail-{name}-windows.zip", ts, folder=False)
    print(f"{path}: the game's {n} files, Python {pin.version}, {len(dists)} libraries")
    return path


def strip_interpreter(py: Path) -> None:
    """What python-build-standalone's interpreter carries that the game never runs, taken
    out: its own pip and setuptools (in its site-packages, as console scripts in `bin/`, and
    as ensurepip's wheels), and the compiled bytes it ships beside a few of its modules (the
    download writes none, and carries the sources). Its site-packages is then empty but for
    its README, and the libraries in it are the lock file's alone."""
    lib = py / "lib" / "python3.11"
    site = lib / "site-packages"
    for p in site.iterdir():
        if p.name != "README.txt":
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    for p in (py / "bin").glob("pip*"):
        p.unlink()
    shutil.rmtree(lib / "ensurepip" / "_bundled", ignore_errors=True)
    for cache in sorted(py.rglob("__pycache__"), reverse=True):
        shutil.rmtree(cache)
    left = [p.name for p in site.iterdir()]
    if left != ["README.txt"]:
        raise SystemExit(f"{site}: {left} left beside the lock file's libraries; refused.")


def build_mac(
    name: str, out: Path, cache: Path, root: Path = ROOT, allow_changed: bool = False
) -> Path:
    sha, ts = commit_of(root)
    pins = [INTERPRETERS["arm64"], INTERPRETERS["x86_64"]]
    with tempfile.TemporaryDirectory() as tmp:
        top = Path(tmp) / f"FreeSail-{name}-mac"
        top.mkdir(parents=True)
        dists: list[str] = []
        for arch in ("arm64", "x86_64"):
            pin = INTERPRETERS[arch]
            py = top / f"python-{arch}"
            with tarfile.open(fetch(pin, cache)) as t:
                staging = Path(tmp) / f"x-{arch}"
                t.extractall(staging, filter="tar")
            (staging / "python").rename(py)
            strip_interpreter(py)
            site = py / "lib" / "python3.11" / "site-packages"
            install_dependencies(arch, site)
            # the game, two folders up from the interpreter's own: site joins a relative
            # line of a .pth file to the site-packages folder it lies in
            (site / "freesail-game.pth").write_text("../../../../game\n", encoding="utf-8")
            lic = top / "licences" / f"libraries-{arch}"
            dists += [f"{d} ({arch})" for d in dependency_licences(site, lic)]
        n = copy_game(top, root, allow_changed)
        fill = {"NAME": name, "COMMIT": sha[:12]}
        launcher = top / "FreeSail.command"
        launcher.write_bytes(_text("FreeSail.command", fill, crlf=False))
        launcher.chmod(0o755)
        (top / "START HERE.txt").write_bytes(_text("START-HERE-mac.txt", fill, crlf=False))
        # python-build-standalone's own licence texts (those of CPython and every library it
        # is built with), from its full archive of the same release (tools/bundle/licences/)
        lic = top / "licences" / "python"
        lic.mkdir(parents=True)
        for p in sorted((HERE / "licences" / "python-build-standalone").iterdir()):
            shutil.copyfile(p, lic / p.name)
        licences_readme(
            top,
            pins,
            dists,
            "macOS (Apple silicon and Intel)",
            "licences/libraries-arm64/<its name>/ and licences/libraries-x86_64/<its name>/",
        )
        path = write_zip(top, out / f"FreeSail-{name}-mac.zip", ts)
    print(f"{path}: the game's {n} files, Python {pins[0].version} twice, {len(dists)} libraries")
    return path


STORED = (".npz", ".zip", ".gz", ".png", ".jpg", ".whl")


def write_zip(top: Path, path: Path, ts: int, folder: bool = True) -> Path:
    """The folder `top` as one zip: entries sorted, dated by `ts`, modes kept, symbolic links
    kept as links (a Mac's unzip makes them). With `folder` (the Mac's), `top`'s name is its
    one first folder, which the Mac's unzip makes and nothing more; without (Windows'), its
    entries lie at the zip's top, and "Extract All" makes the one folder, named for the zip
    (a folder inside would be a folder inside a folder)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = time.gmtime(max(ts, 315532800))[:6]
    entries = sorted(p for p in top.rglob("*") if p.is_file() or p.is_symlink())
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in entries:
            arc = (f"{top.name}/" if folder else "") + p.relative_to(top).as_posix()
            info = zipfile.ZipInfo(arc, date_time=stamp)
            info.create_system = 3  # unix, so that the modes are read
            st = p.lstat()
            if stat.S_ISLNK(st.st_mode):
                info.external_attr = (stat.S_IFLNK | 0o755) << 16
                info.compress_type = zipfile.ZIP_STORED
                z.writestr(info, os.readlink(p))
                continue
            mode = 0o755 if st.st_mode & 0o111 else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = (
                zipfile.ZIP_STORED if p.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
            )
            with open(p, "rb") as f, z.open(info, "w") as w:
                shutil.copyfileobj(f, w, 1 << 20)
    return path


# ---------------------------------------------------------------------------
# The lock files
# ---------------------------------------------------------------------------


def requirements(root: Path = ROOT) -> list[str]:
    """The game's base dependencies and its `EXTRAS`, as pyproject.toml says them."""
    import tomllib

    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    reqs = list(project["dependencies"])
    for extra in EXTRAS:
        reqs += project["optional-dependencies"][extra]
    return reqs


def lock(exclude_newer: str) -> None:
    """The three lock files resolved again by uv from pyproject.toml's base and extras, for
    each platform, with every artifact's sha256 and nothing newer than `exclude_newer`."""
    with tempfile.TemporaryDirectory() as tmp:
        given = Path(tmp) / "requirements.in"
        given.write_text("\n".join(requirements()) + "\n", encoding="utf-8")
        for which, name in LOCK_FILES.items():
            subprocess.run(
                [
                    "uv",
                    "pip",
                    "compile",
                    "--quiet",
                    str(given),
                    "--python-version",
                    "3.11",
                    "--python-platform",
                    UV_PLATFORMS[which],
                    "--generate-hashes",
                    # wheels alone, and those the platform takes: cryptography's Intel Mac
                    # wheels stop at 48, which uv would otherwise not notice
                    "--only-binary",
                    ":all:",
                    "--no-header",
                    "--no-annotate",
                    "--exclude-newer",
                    exclude_newer,
                    "-o",
                    str(LOCKS / name),
                ],
                check=True,
            )
            body = (LOCKS / name).read_text(encoding="utf-8")
            head = (
                f"# The libraries of FreeSail's download for {UV_PLATFORMS[which]} (package 130),\n"
                f"# resolved by `python tools/bundle.py lock --exclude-newer {exclude_newer}`\n"
                "# from pyproject.toml's base, server and agents; installed --require-hashes.\n"
            )
            (LOCKS / name).write_text(head + body, encoding="utf-8")


# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for which in ("windows", "mac"):
        p = sub.add_parser(which, help=f"build the {which} download")
        p.add_argument("--name", required=True, help="the download's name, e.g. gate-m7")
        p.add_argument("--out", default="dist", help="the folder the zip is written in")
        p.add_argument("--cache", default=str(Path(tempfile.gettempdir()) / "freesail-pins"))
        p.add_argument(
            "--allow-changed",
            action="store_true",
            help="a trial: build from the checkout's files though they differ from the commit",
        )
    sub.add_parser("files", help="list the game's files a download ships")
    lk = sub.add_parser("lock", help="resolve the lock files again (needs uv)")
    lk.add_argument("--exclude-newer", required=True, help="a date, e.g. 2026-11-13")
    args = ap.parse_args(argv)
    if args.cmd == "files":
        out = io.StringIO()
        for n in game_files():
            out.write(n + "\n")
        sys.stdout.write(out.getvalue())
        return 0
    if args.cmd == "lock":
        lock(args.exclude_newer)
        return 0
    name = args.name
    if not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789.-" for c in name.lower()):
        raise SystemExit("A download's name is letters, figures, dots and dashes.")
    build = build_windows if args.cmd == "windows" else build_mac
    build(name, Path(args.out).resolve(), Path(args.cache), ROOT, args.allow_changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
