"""Unpack the native files shipped inside a platform-specific zipapp: the UI asset dependencies and the DLL build tools."""
import hashlib
import io
import json
from pathlib import Path
import os
import shutil
import sys
import sysconfig
import tempfile
from zipfile import ZipFile

from deadlock_tools import config


def unpack(name, same_python=False):
    """The folder holding the zipapp's bundled <name>.zip, unpacked once into the user's cache; None if it has none.
    same_python: refuse to use it with another Python version or platform than the zipapp was built with."""
    with ZipFile(config.ZIPAPP) as app:
        if name + ".json" not in app.namelist():
            return None
        manifest = json.loads(app.read(name + ".json"))
        if same_python and (manifest["python"], manifest["platform"]) != (sys.implementation.cache_tag, sysconfig.get_platform()):
            raise ImportError("The bundled UnityPy files require Python %s on %s."
                              % (manifest["python"], manifest["platform"]))
        cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "deadlock-tools"
        target = cache / (name + "-" + manifest["sha256"])
        if target.is_dir():
            return target
        data = app.read(name + ".zip")
    if hashlib.sha256(data).hexdigest() != manifest["sha256"]:
        raise ImportError("The bundled %s archive failed its checksum." % name)
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix="." + name + "-", dir=cache))
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            archive.extractall(staging)
        for program in manifest.get("programs", ()):       # a zip does not restore the executable bit
            (staging / program).chmod(0o755)
        try:
            staging.rename(target)
        except OSError:
            if not target.is_dir():
                raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return target


def load_asset_tools():
    if config.ZIPAPP:
        target = unpack("ui-assets", same_python=True)
        if target and str(target) not in sys.path:
            sys.path.insert(0, str(target))

    import UnityPy
    from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

    return UnityPy, TypeTreeGenerator
