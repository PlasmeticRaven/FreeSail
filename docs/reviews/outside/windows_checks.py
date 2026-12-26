"""Windows probes for review 7. From the launcher's checkout with its dependencies."""

import ctypes
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def fixture(base):
    sys.path.insert(0, str(Path.cwd()))
    import pytest
    from tests.test_windows_tests import checkout

    with pytest.MonkeyPatch.context() as patch:
        root = checkout.__wrapped__(base, patch)
    (root / "tools").mkdir()
    shutil.copy("tools/windows_tests.py", root / "tools")
    return root


def interrupt(root):
    kernel = ctypes.windll.kernel32

    def alone():
        ids = (ctypes.c_ulong * 16)()
        return kernel.GetConsoleProcessList(ids, 16) == 1 and ids[0] == os.getpid()

    if not alone():
        raise RuntimeError("no private console")
    out = root / "windows-tests"
    marker = out / "begun"
    cmd = ["cmd.exe", "/d", "/c", "py", r"tools\windows_tests.py", "HEAD"]
    with subprocess.Popen(
        cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    ) as p:
        signal.signal(signal.SIGINT, lambda *args: None)
        for _ in range(450):
            if marker.exists() or p.poll() is not None:
                break
            time.sleep(0.1)
        if not marker.exists():
            raise RuntimeError(f"no test began, exit {p.poll()}")
        second = subprocess.run(
            cmd, cwd=root, stdin=subprocess.DEVNULL, capture_output=True, timeout=40
        )
        print("second exit", second.returncode, "busy", b"running already" in second.stdout)
        started = time.monotonic()
        if not kernel.GenerateConsoleCtrlEvent(0, 0):
            raise RuntimeError("no console event")
        lines = p.communicate(timeout=50)[0]
        print(
            "cmd exit",
            p.returncode,
            "stop message",
            b"Stopped, at your word." in lines,
            "seconds",
            round(time.monotonic() - started, 1),
        )
    for _ in range(60):
        if alone():
            break
        time.sleep(0.1)
    print("console empty except controller", alone())


def check(base):
    root = fixture(base)
    from tests.test_windows_tests import W, _git

    (root / "tests" / "test_pause.py").write_text(
        "import time, os\nfrom pathlib import Path\ndef test_pause():\n"
        "    Path(os.environ['REVIEW_MARKER']).touch()\n    time.sleep(20)\n"
    )
    _git(root, "add", "tests/test_pause.py")
    _git(root, "commit", "-qm", "pause")
    assert (
        Path(_git(root, "remote", "get-url", "origin")).resolve() == (base / "theirs.git").resolve()
    )
    out = root / "windows-tests"
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    env = dict(os.environ, REVIEW_MARKER=str(out / "begun"), VIRTUAL_ENV=sys.prefix)
    r = subprocess.run(
        [sys._base_executable, __file__, "_private", str(root)],
        creationflags=subprocess.CREATE_NEW_CONSOLE,
        startupinfo=info,
        env=env,
        capture_output=True,
        timeout=110,
    )
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace").splitlines()[-1])
    print(r.stdout.decode().strip())
    with W.one_at_a_time(out):
        print(
            "relocked",
            True,
            "scratch",
            (root.parent / "FreeSail-windows-tests").exists(),
            "trees",
            len(_git(root, "worktree", "list").splitlines()),
        )
    print(
        "whole",
        len(list(out.glob("*/whole-log.txt"))),
        "short",
        len(list(out.glob("*/short-result.txt"))),
    )
    fake = "\u00c5land"
    home = base / fake
    home.mkdir()
    (root / "tests" / "test_pause.py").write_text(
        "import os, pytest\nfrom pathlib import Path\nname=Path.home().name\n"
        "@pytest.mark.parametrize('n',[name,os.path.normcase(name)])\n"
        "def test_bad(n): assert not n\n"
    )
    env.update(USERPROFILE=str(home), USERNAME=fake)
    done = subprocess.run(
        [sys.executable, r"tools\windows_tests.py"],
        env=env,
        cwd=root,
        capture_output=True,
        timeout=100,
    )
    assert done.returncode == 1
    short = next(out.glob("*/short-result.txt")).read_text(encoding="utf-8")
    assert "Failed: 2" in short
    for n in [fake, os.path.normcase(fake)]:
        print(
            "original" if n == fake else "normalised",
            "recoverable",
            n.encode("unicode_escape").decode() in short or n in short,
        )
    print("normal scratch", (root.parent / "FreeSail-windows-tests").exists())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "_private":
        interrupt(Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as folder:
            check(Path(folder))
