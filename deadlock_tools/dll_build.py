"""Build the custom-module code into Assembly-CSharp.dll. The editor and the command-line tools run these steps for you.

    modules  MANAGED INPUT_DLL OUTPUT_DLL             every ship module in dll_modules/
    stats    MANAGED INPUT_DLL OUTPUT_DLL             the commander stat effects alone
    levels   MANAGED INPUT_DLL OUTPUT_DLL SOURCE_CS   the generated commander unlock-level code
    enum     MANAGED INPUT_DLL OUTPUT_DLL [--squadron|--munition] ID=NAME [ID=NAME ...]
    check                                             test the build tools, without game files

MANAGED is the game's Managed folder. Nothing is installed into the game.

The downloads carry the build tools: the C# compiler (mcs), Mono.Cecil, the two merge programs and, on Linux, the Mono
runtime. Windows runs them with the .NET Framework that is part of Windows. A source checkout uses dist/dll-tools (made
by scripts/build_dll_tools.py) if it is there, otherwise the system's mono, mcs and Mono.Cecil.
"""
import glob
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from zipfile import ZipFile

from deadlock_tools import bundled_assets
from deadlock_tools import config

FRAMEWORK = ("mscorlib.dll", "System.dll", "System.Core.dll")
REFERENCES = ("Assembly-CSharp.dll", "Assembly-CSharp-firstpass.dll", "UnityEngine.dll", "UnityEngine.CoreModule.dll",
              "UnityEngine.UI.dll", "UnityEngine.TextRenderingModule.dll", "UnityEngine.UIModule.dll")
SOURCES = ("CustomArmourRepairModule", "CustomArmourRepairDrones", "CustomArmourRepairDroneModule",
           "CustomArmourRepairDroneAction", "CustomSquadronReplacementModule", "CustomCampaignRefit",
           "CustomDroneResupplyModule", "CustomMagazineCapacityModule", "CustomRepairBaySlots",
           "CustomInstantPlatingModule", "CustomInstantPlatingAction", "CustomEmpPulseModule", "CustomEmpPulseAction",
           "CustomTargetedEmpModule", "CustomTargetedEmpAction", "CustomVortexCrushModule", "CustomVortexCrushAction",
           "CustomMissileScreenModule", "CustomMissileScreenAction", "CustomCommanderStatModifiers",
           "CustomSkirmishFleetCap", "CustomBattleHud", "CustomSubsystemModifiers", "CustomModuleSubsystems",
           "CustomStealthFallback", "CustomJamming", "CustomPerformanceLog", "CustomReplayMemory")
# The order types are merged in: a type must follow the ones it refers to.
MERGE_ORDER = ("CustomModuleSubsystems", "CustomArmourRepairModule", "CustomSquadronReplacementModule",
               "CustomArmourRepairDroneModule", "CustomCampaignRefit", "CustomDroneResupplyModule",
               "CustomMagazineCapacityModule", "CustomRepairBaySlots", "CustomBattleHud", "CustomInstantPlatingModule",
               "CustomInstantPlatingAction", "CustomEmpPulseModule", "CustomEmpPulseAction", "CustomTargetedEmpModule",
               "CustomTargetedEmpAction", "CustomVortexCrushModule", "CustomVortexCrushAction",
               "CustomMissileScreenModule", "CustomMissileScreenAction", "CustomCommanderStatModifiers",
               "CustomSkirmishFleetCap", "CustomSubsystemModifiers", "CustomStealthFallback", "CustomJamming",
               "CustomArmourRepairDroneAction", "CustomArmourRepairDrones", "CustomPerformanceLog",
               "CustomReplayMemory")
PROGRAMS = ("merge_custom_modules", "add_ship_type_enum")
SYSTEM_CECIL = "/usr/lib/mono/gac/Mono.Cecil/0.11.*/Mono.Cecil.dll"
MISSING = ("The tools that build the custom-module DLL are missing. The Linux and Windows downloads include them. In a source "
           "checkout, run  python scripts/build_dll_tools.py  once, or install Mono with its C# compiler (mcs) and "
           "Mono.Cecil 0.11.")


class BuildError(Exception):
    pass


def read_source(name):
    """A C# source of the project (dll_modules/X.cs or scripts/X.cs), also from inside the downloads."""
    if config.ZIPAPP:
        with ZipFile(config.ZIPAPP) as app:
            return app.read(name).decode("utf-8-sig")
    root = getattr(sys, "_MEIPASS", None) or config.PROJECT_DIR
    return (Path(root) / name).read_text(encoding="utf-8-sig")


def tools_folder():
    """The build tools that came with this copy, or None."""
    if config.ZIPAPP:
        return bundled_assets.unpack("dll-tools")
    root = getattr(sys, "_MEIPASS", None) or os.path.join(config.PROJECT_DIR, "dist")
    folder = Path(root) / "dll-tools"
    if not (folder / "mcs.exe").is_file():
        return None
    if not getattr(sys, "frozen", False):
        for name in PROGRAMS:
            source = Path(config.PROJECT_DIR) / "scripts" / (name + ".cs")
            if source.stat().st_mtime > (folder / (name + ".exe")).stat().st_mtime:
                raise BuildError("%s changed since dist/dll-tools was built. Run  python scripts/build_dll_tools.py  again."
                                 % source.name)
    return folder


def available():
    """can this copy build the DLL?"""
    if config.ZIPAPP or tools_folder():
        return True
    return bool(os.name != "nt" and shutil.which("mono") and shutil.which("mcs") and glob.glob(SYSTEM_CECIL))


def mono_runtime(folder):
    """(argv prefix, environment) that run a .NET program; Windows runs it itself."""
    if os.name == "nt":
        return [], {}
    bundled = folder and folder / "mono/bin/mono"
    if bundled and bundled.is_file() and sysconfig.get_platform() == "linux-x86_64":
        return [str(bundled)], {"MONO_PATH": str(folder / "mono/lib/mono/4.5")}    # its class libraries: it has no GAC
    system = shutil.which("mono")
    if not system:
        raise BuildError(MISSING)
    return [system], {}


class Tools:
    """The compiler and the merge programs, ready to run. work is a temporary folder."""

    def __init__(self, work):
        self.work, folder = work, tools_folder()
        self.runtime, extra = mono_runtime(folder)
        self.env = {**{key: value for key, value in os.environ.items() if not key.startswith("MONO_")}, **extra}
        if folder:
            self.compiler = self.runtime + [str(folder / "mcs.exe")]
            self.programs = {name: folder / (name + ".exe") for name in PROGRAMS}
            return
        self.programs = {}
        compiler, cecil = shutil.which("mcs"), sorted(glob.glob(SYSTEM_CECIL))
        if os.name == "nt" or not compiler or not cecil:
            raise BuildError(MISSING)
        self.compiler, self.cecil = [compiler], shutil.copy(cecil[-1], work)

    def run(self, command, **env):
        sys.stdout.flush()
        try:
            result = subprocess.run([str(part) for part in command], env={**self.env, **env})
        except OSError as error:
            raise BuildError("could not start %s: %s" % (command[0], error)) from error
        if result.returncode:
            raise BuildError("%s failed (exit code %d)" % (os.path.basename(str(command[len(self.runtime)])), result.returncode))

    def program(self, name, *args, **env):
        if name not in self.programs:                      # system Mono: compile it first
            source, target = self.work / (name + ".cs"), self.work / (name + ".exe")
            source.write_text(read_source("scripts/%s.cs" % name), encoding="utf-8")
            self.run(self.compiler + ["-out:%s" % target, "-r:%s" % self.cecil, source])
            self.programs[name] = target
        self.run(self.runtime + [self.programs[name], *args], **env)

    def compile(self, managed, output, sources, references):
        """Compile against the game's own framework (Managed/mscorlib.dll, System*.dll), not a newer one: a method the
        game's runtime lacks is then a build error instead of a MissingMethodException in game."""
        self.run(self.compiler + ["-target:library", "-noconfig", "-nostdlib", "-out:%s" % output]
                 + ["-r:%s" % (managed / name) for name in references] + list(sources))


def need(*paths):
    for path in paths:
        if not path.is_file():
            raise BuildError("Missing file: %s" % path)


def build(tools, managed, source, output, types, code):
    """Compile the {name: C# text} in code against the game and merge types into source, writing output."""
    references = FRAMEWORK + REFERENCES
    need(source, *(managed / name for name in references))
    files = []
    for name, text in code.items():
        files.append(tools.work / (name + ".cs"))
        files[-1].write_text(text, encoding="utf-8")
    library = tools.work / "CustomModules.dll"
    tools.compile(managed, library, files, references)
    current = source
    for index, name in enumerate(types):
        target = tools.work / ("merged-%d.dll" % index)
        update = ["--update"] if len(types) == 1 and name.encode() in source.read_bytes() else []
        tools.program("merge_custom_modules", current, library, target, managed, name, *update)
        if current != source:
            current.unlink()
        current = target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(current, output)
    print("Created DLL candidate: %s (not installed)" % output)


def add_members(tools, managed, source, output, specs):
    need(source, managed / "UnityEngine.CoreModule.dll")
    output.parent.mkdir(parents=True, exist_ok=True)
    tools.program("add_ship_type_enum", source, output, *specs, BSG_MANAGED_DIR=str(managed))


def check(tools):
    """Compile a tiny library and add an enum member to it: runs the compiler, Mono.Cecil and a merge program."""
    library, output = tools.work / "check.dll", tools.work / "checked.dll"
    source = tools.work / "check.cs"
    source.write_text("public enum Check { ColonialBattlestarMercury = 29 }\n", encoding="utf-8")
    framework = Path(os.environ["SystemRoot"], "Microsoft.NET/Framework64/v4.0.30319") if os.name == "nt" else None
    tools.run(tools.compiler + ["-target:library"]
              + (["-noconfig", "-nostdlib", "-r:%s" % (framework / "mscorlib.dll")] if framework else []) + ["-out:%s" % library, source])
    tools.program("add_ship_type_enum", library, output, "300=CheckMember")
    if b"CheckMember" not in output.read_bytes():
        raise BuildError("the enum member was not added")
    for name in SOURCES + ("CustomCommanderAbilityLevels",):
        read_source("dll_modules/%s.cs" % name)
    print("The DLL build tools work: %s" % " ".join(tools.compiler))


def command(*args):
    """argv that runs a step as its own process, from config.PROJECT_DIR"""
    if getattr(sys, "frozen", False):
        start = [sys.executable]
    else:
        start = [sys.executable, config.ZIPAPP] if config.ZIPAPP else [sys.executable, "-m", "deadlock_tools"]
    return start + ["dllbuild"] + [str(arg) for arg in args]


def main():
    args = sys.argv[1:]
    step = args[0] if args else ""
    counts = {"modules": 4, "stats": 4, "levels": 5, "check": 1}
    if step in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    if step != "enum" and len(args) != counts.get(step) or step == "enum" and len(args) < 5:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        with tempfile.TemporaryDirectory(prefix="deadlock-dll-") as work:
            tools = Tools(Path(work))
            if step == "check":
                check(tools)
                return 0
            managed, source, output = (Path(path).resolve() for path in args[1:4])
            if step == "enum":
                add_members(tools, managed, source, output, args[4:])
            elif step == "levels":
                build(tools, managed, source, output, ("CustomCommanderAbilityLevels",),
                      {"CustomCommanderAbilityLevels": Path(args[4]).read_text(encoding="utf-8-sig")})
            else:
                names = SOURCES if step == "modules" else ("CustomCommanderStatModifiers",)
                build(tools, managed, source, output, MERGE_ORDER if step == "modules" else names,
                      {name: read_source("dll_modules/%s.cs" % name) for name in names})
    except (BuildError, OSError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    return 0
