#!/usr/bin/env python3
"""Build dist/dll-tools: the C# compiler, Mono.Cecil, the merge programs and (on Linux) the Mono runtime.

    python scripts/build_dll_tools.py

The downloads carry this folder, so building custom ship modules needs nothing else installed. Mono comes from a pinned
conda-forge package (183 MB; its Linux runtime needs glibc 2.17 or newer), Mono.Cecil from a pinned NuGet package. Both
downloads are kept in dist/. Windows runs the programs with its own .NET Framework, so it gets no runtime;
scripts/retarget_mcs.cs makes the compiler fit it.
"""
import atexit
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import urllib.request
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
from deadlock_tools.dll_build import FRAMEWORK, PROGRAMS, mono_runtime                # noqa: E402

PACKAGE = "mono-6.12.0.199-h7955e40_0"
URL = "https://conda.anaconda.org/conda-forge/linux-64/%s.conda" % PACKAGE
SHA256 = "39a4620914834d31788eb6c70e547ce7eaa7c7b6ee13e19e3518f51a54fc1c59"
API = "lib/mono/4.5-api/"                                               # what the merge programs are compiled against
COMPILER = {"lib/mono/4.5/mcs.exe": "mcs-original.exe"}
CECIL_URL = "https://api.nuget.org/v3-flatcontainer/mono.cecil/0.11.1/mono.cecil.0.11.1.nupkg"
CECIL_SHA256 = "27cfa8380fda2488ade279a167736e809291ba91e9f52822bd1654bcc1cffa30"
RUNTIME = {"bin/mono-sgen": "mono/bin/mono", "etc/mono/config": "mono/etc/mono/config",
           "etc/mono/4.5/machine.config": "mono/etc/mono/4.5/machine.config",
           "lib/libmono-native.so.0.0.0": "mono/lib/libmono-native.so",
           "lib/libMonoPosixHelper.so": "mono/lib/libMonoPosixHelper.so",
           **{"lib/mono/4.5/" + name: "mono/lib/mono/4.5/" + name for name in (
               "mscorlib.dll", "System.dll", "System.Core.dll", "System.Xml.dll", "System.Configuration.dll",
               "System.Security.dll", "Mono.Security.dll", "System.Numerics.dll")}}
LICENCE = "info/licenses/LICENSE"
CECIL_LICENCE = """Mono.Cecil

Copyright (c) 2008 - 2015 Jb Evain
Copyright (c) 2008 - 2011 Novell, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.


Mono (runtime, class libraries and the mcs C# compiler, from https://www.mono-project.com)

"""


def download(url, sha256):
    path = DIST / url.rsplit("/", 1)[1]
    if not path.is_file():
        print("downloading", url, flush=True)
        partial = path.with_suffix(".part")
        with urllib.request.urlopen(url) as response, open(partial, "wb") as output:
            shutil.copyfileobj(response, output)
        partial.replace(path)
    with open(path, "rb") as stream:
        digest = hashlib.sha256()
        while block := stream.read(1 << 20):
            digest.update(block)
    if digest.hexdigest() != sha256:
        path.unlink()
        raise SystemExit(path.name + " failed its checksum")
    return path


def zstd_reader():
    """a function that decompresses a zstandard stream; older Pythons fetch the zstandard package for it"""
    try:
        from compression import zstd                                    # Python 3.14
        return zstd.open
    except ImportError:
        pass
    try:
        import zstandard
    except ImportError:
        folder = tempfile.mkdtemp(prefix="zstandard-")
        atexit.register(shutil.rmtree, folder, True)
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        "--target", folder, "zstandard"], check=True)
        sys.path.insert(0, folder)
        import zstandard
    return zstandard.ZstdDecompressor().stream_reader


def read_members(package, wanted):
    """{name: bytes} of the wanted files in both parts of a .conda package"""
    decompress = zstd_reader()
    found = {}
    with ZipFile(package) as archive:
        for part in ("pkg", "info"):
            with archive.open("%s-%s.tar.zst" % (part, PACKAGE)) as packed, \
                    decompress(packed) as stream, \
                    tarfile.open(fileobj=io.BufferedReader(stream), mode="r|") as tar:
                for member in tar:
                    if member.name in wanted and member.isfile():
                        found[member.name] = tar.extractfile(member).read()
    missing = sorted(set(wanted) - set(found))
    if missing:
        raise SystemExit("the Mono package lacks " + ", ".join(missing))
    return found


def main():
    windows = os.name == "nt"
    if not windows and sysconfig.get_platform() != "linux-x86_64":
        raise SystemExit("the DLL tools can be built on 64-bit Windows and Linux only")
    DIST.mkdir(exist_ok=True)
    layout = {**COMPILER, **({} if windows else RUNTIME)}
    files = read_members(download(URL, SHA256), {*layout, LICENCE, *(API + name for name in FRAMEWORK)})
    target, staging = DIST / "dll-tools", DIST / "dll-tools.new"
    api = DIST / "dll-tools-api"
    for folder in (staging, api):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
    for name, place in layout.items():
        path = staging / place
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[name])
    for name in FRAMEWORK:
        (api / name).write_bytes(files[API + name])
    with ZipFile(download(CECIL_URL, CECIL_SHA256)) as package:
        (staging / "Mono.Cecil.dll").write_bytes(package.read("lib/net40/Mono.Cecil.dll"))
    (staging / "LICENSES.txt").write_bytes(CECIL_LICENCE.encode() + files[LICENCE])
    if not windows:
        for path in (staging / "mono/bin/mono", *(staging / "mono/lib").glob("*.so")):
            os.chmod(path, 0o755)
            subprocess.run(["strip", str(path)], check=True)
    runtime, extra = mono_runtime(staging)

    def run(*command):
        subprocess.run([str(part) for part in command], check=True, env={**os.environ, **extra})

    def compile_program(compiler, name):
        run(*compiler, "-noconfig", "-nostdlib", "-out:%s" % (staging / (name + ".exe")), "-r:%s" % (staging / "Mono.Cecil.dll"),
            *("-r:%s" % (api / ref) for ref in FRAMEWORK), ROOT / "scripts" / (name + ".cs"))

    original, retarget = staging / "mcs-original.exe", staging / "retarget_mcs.exe"
    windows_compiler = Path(os.environ.get("SystemRoot", ""), "Microsoft.NET/Framework64/v4.0.30319/csc.exe")
    compile_program([windows_compiler] if windows else [*runtime, original], "retarget_mcs")
    run(*runtime, retarget, original, staging / "mcs.exe")
    original.unlink()
    retarget.unlink()
    for name in PROGRAMS:
        compile_program([*runtime, staging / "mcs.exe"], name)
    shutil.rmtree(api)
    shutil.rmtree(target, ignore_errors=True)
    staging.rename(target)
    print("wrote", target, "(%d KB)" % (sum(p.stat().st_size for p in target.rglob("*") if p.is_file()) // 1024))


if __name__ == "__main__":
    main()
