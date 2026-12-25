"""Campaign refit pairs: the settings file, the CLI, the editor endpoint, and the built game module.

The CLI and editor tests need the vanilla level data from regression_inputs.json; the module test also needs mono, mcs
and the Mono.Cecil build_custom_modules.sh uses."""
import json, os, shutil, subprocess, sys, tempfile, threading, unittest

from deadlock_tools import mechanics

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
INPUTS = os.path.join(HERE, "regression_inputs.json")
CECIL = "/usr/lib/mono/gac/Mono.Cecil/0.11.1.0__0738eb9f132ed756/Mono.Cecil.dll"      # as in build_custom_modules.sh
DEFAULT = [[0, 24], [29, 206]]


def inputs():
    if not os.path.isfile(INPUTS): return {}
    with open(INPUTS) as stream: return json.load(stream)


CFG = inputs()
LEVELS = CFG.get("levels") if os.path.isfile(os.path.join(CFG.get("levels") or "", "level0")) else None
MANAGED = CFG.get("managed") if os.path.isfile(os.path.join(CFG.get("managed") or "", "Assembly-CSharp.dll")) else None


class Settings(unittest.TestCase):
    def test_round_trip_and_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, mechanics.FILE)
            self.assertEqual(mechanics.read(path)["campaign_refit_pairs"], DEFAULT)
            for pairs, line in (([[1, 15], [3, 13]], "1:15,3:13"), ([], "none")):
                mechanics.write(path, {"campaign_refit_pairs": pairs})
                with open(path) as stream: self.assertIn("campaign_refit_pairs " + line, stream.read().splitlines())
                self.assertEqual(mechanics.read(path)["campaign_refit_pairs"], pairs)
            with open(path, "w") as stream: stream.write("campaign_refit on\ncampaign_refit_pairs 1:x\n")
            self.assertEqual(mechanics.read(path)["campaign_refit_pairs"], DEFAULT)
            mechanics.read(path)["campaign_refit_pairs"].append([5, 6])
            self.assertEqual(mechanics.DEFAULTS["campaign_refit_pairs"], DEFAULT)       # callers get a copy

    def test_bad_pairs(self):
        for bad in ("0:24", [[0]], [[0, 0]], [[0, 24], [0, 1]], [[0, "24"]], [[-1, 2]], [[True, 2]], None):
            with self.assertRaises(ValueError): mechanics.refit_pairs(bad)


@unittest.skipUnless(LEVELS and MANAGED, "needs the vanilla level data")
class Tools(unittest.TestCase):
    def cli(self, out, *args):
        return subprocess.run([sys.executable, "-m", "deadlock_tools", "dll", "mechanics", "-o", out, "--levels", LEVELS,
                               "--dll", os.path.join(MANAGED, "Assembly-CSharp.dll"), "--bundles", out, *args],
                              cwd=ROOT, capture_output=True, text=True)

    def pairs(self, out):
        return mechanics.read(os.path.join(out, "bundles", mechanics.FILE))["campaign_refit_pairs"]

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            for args, expected in ((("--refit-pair", "Artemis", "15"), DEFAULT + [[1, 15]]),
                                   (("--refit-pair", "1", "ranger"), DEFAULT + [[1, 3]]),            # replaces the target
                                   (("--remove-refit-pair", "jupiter-battlestar"), [[29, 206], [1, 3]]),
                                   (("--clear-refit-pairs", "--refit-pair", "adamant", "Colonial Orion"), [[5, 26]]),
                                   (("--clear-refit-pairs",), []), (("--reset-refit-pairs",), DEFAULT)):
                run = self.cli(tmp, *args)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(self.pairs(tmp), expected)
            for bad in (("--refit-pair", "1", "7"), ("--refit-pair", "1", "11"), ("--refit-pair", "1", "1"),
                        ("--refit-pair", "nothing", "1"), ("--remove-refit-pair", "5")):       # fighter, Daidalos, itself
                self.assertNotEqual(self.cli(tmp, *bad).returncode, 0, bad)
            self.assertEqual(self.pairs(tmp), DEFAULT)
            listed = self.cli(tmp, "--list-refit-ships").stdout
            self.assertIn("artemis", listed)
            self.assertNotIn("viper", listed)

    def test_editor(self):
        from deadlock_tools import editor, shipdb as sd
        with tempfile.TemporaryDirectory() as tmp:
            db = sd.Db(os.path.join(MANAGED, "Assembly-CSharp.dll"), os.path.join(LEVELS, "level0"))
            project = editor.Project.__new__(editor.Project)
            project.work, project.backups = os.path.join(tmp, "work"), os.path.join(tmp, "work-backups")
            project.work_paths, project.bundles, project.lock = {"bundles": project.work}, None, threading.Lock()
            project.view = lambda fresh=False: db
            loaded = project.mechanics_settings()
            self.assertEqual(loaded["campaign_refit_pairs"], DEFAULT)
            self.assertIn({"id": 1, "name": "artemis"}, loaded["refit_ships"])
            # 206 is not in the vanilla table: the default pair must not block a save
            saved = project.mechanics_settings({"campaign_refit": True, "campaign_refit_pairs": DEFAULT + [[1, 15]]})
            self.assertEqual(saved["campaign_refit_pairs"], DEFAULT + [[1, 15]])
            for bad in ([[1, 7]], [[1, 999]], [[1, 15], [1, 3]]):
                with self.assertRaises(ValueError): project.mechanics_settings({"campaign_refit_pairs": bad})
            self.assertEqual(project.mechanics_settings()["campaign_refit_pairs"], DEFAULT + [[1, 15]])


HARNESS = r"""
using System; using System.IO; using System.Reflection; using System.Reflection.Emit;
static class Harness {
  // the type's static constructor reads settings through the Unity engine, which is not running here
  static void SkipSettings(string path) {
    var resolver = new Mono.Cecil.DefaultAssemblyResolver(); resolver.AddSearchDirectory(Path.GetDirectoryName(path));
    var module = Mono.Cecil.ModuleDefinition.ReadModule(new MemoryStream(File.ReadAllBytes(path)), new Mono.Cecil.ReaderParameters { AssemblyResolver = resolver });
    foreach (var t in module.Types)
      if (t.Name == "CustomCampaignRefit")
        foreach (var m in t.Methods)
          if (m.Name == ".cctor") { m.Body.Instructions.Clear(); m.Body.Instructions.Add(Mono.Cecil.Cil.Instruction.Create(Mono.Cecil.Cil.OpCodes.Ret)); }
    module.Write(path);
  }
  static void Main(string[] a) {
    if (a.Length > 1) { SkipSettings(a[0]); return; }
    var type = Assembly.LoadFrom(a[0]).GetType("CustomCampaignRefit", true);
    var all = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
    foreach (var m in type.GetMethods(all)) m.MethodHandle.GetFunctionPointer();       // compiles it: rejects invalid IL
    var bad = AppDomain.CurrentDomain.DefineDynamicAssembly(new AssemblyName("bad"), AssemblyBuilderAccess.Run).DefineDynamicModule("bad").DefineType("Bad");
    var il = bad.DefineMethod("M", MethodAttributes.Public | MethodAttributes.Static).GetILGenerator();
    il.Emit(OpCodes.Add); il.Emit(OpCodes.Pop); il.Emit(OpCodes.Ret);
    try { bad.CreateType().GetMethod("M").MethodHandle.GetFunctionPointer(); throw new Exception("invalid IL was accepted"); }
    catch (InvalidProgramException) { Console.WriteLine("compiled"); }
  }
}
"""
DRIVER = r"""
static class Driver {
  static void Main(string[] a) {
    foreach (string id in a) System.Console.Write(CustomCampaignRefit.TargetType(int.Parse(id)) + " ");
    System.Console.Write(CustomCampaignRefit.ScaleDamage(900f, 1000f, 500f) + " " + CustomCampaignRefit.ScaleDamage(900f, 1000f, 2000f)
      + " " + CustomCampaignRefit.ScaleDamage(5f, 10f, 0f));
  }
}
"""
UNITY = r"""
namespace UnityEngine { public static class Application { public static string streamingAssetsPath = System.Environment.GetEnvironmentVariable("REFIT_DIR"); } }
"""


def method(source, signature):
    """The text of one method of the module, so that its logic runs without Unity."""
    start = source.index(signature); depth = 0
    for index in range(source.index("{", start), len(source)):
        depth += {"{": 1, "}": -1}.get(source[index], 0)
        if depth == 0: return source[start:index + 1]


@unittest.skipUnless(shutil.which("mono") and shutil.which("mcs"), "needs mono and mcs")
class Module(unittest.TestCase):
    def test_pairs_and_damage(self):
        with open(os.path.join(ROOT, "dll_modules", "CustomCampaignRefit.cs")) as stream: source = stream.read()
        parts = [method(source, s) for s in ("private static string ReadPairs()", "public static int TargetType(",
                                             "public static float ScaleDamage(")]
        code = ("using System; using System.IO; using UnityEngine;\n" + UNITY + "static class CustomCampaignRefit {\n"
                'static readonly string OptionsPath = Path.Combine(Application.streamingAssetsPath, "deadlock-mechanics.txt");\n'
                "static readonly string RefitPairs = ReadPairs();\n" + "\n".join(parts) + "}\n" + DRIVER)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "refit.cs"); exe = os.path.join(tmp, "refit.exe")
            with open(path, "w") as stream: stream.write(code)
            subprocess.run(["mcs", "-out:" + exe, path], check=True, capture_output=True)
            for pairs, expected in ((None, "24 206 -1"), ([[1, 15], [0, 1]], "1 -1 15"), ([], "-1 -1 -1")):
                if pairs is not None: mechanics.write(os.path.join(tmp, mechanics.FILE), {"campaign_refit_pairs": pairs})
                run = subprocess.run(["mono", exe, "0", "29", "1"], env=dict(os.environ, REFIT_DIR=tmp), capture_output=True, text=True)
                self.assertEqual(run.stdout, expected + " 450 900 0", run.stderr)

    @unittest.skipUnless(MANAGED, "needs the vanilla Managed folder")
    def test_merged_module_compiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "Managed"); shutil.copytree(MANAGED, folder)
            dll = os.path.join(folder, "Assembly-CSharp.dll"); out = os.path.join(tmp, "out.dll")
            build = subprocess.run(["bash", os.path.join(ROOT, "scripts", "build_custom_modules.sh"), MANAGED, dll, out],
                                   capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
            os.replace(out, dll)
            for name in os.listdir(folder):                      # the system Mono only runs with its own framework
                if name == "mscorlib.dll" or name.startswith(("System.", "Mono.")): os.remove(os.path.join(folder, name))
            source = os.path.join(tmp, "h.cs"); exe = os.path.join(tmp, "h.exe")
            with open(source, "w") as stream: stream.write(HARNESS)
            subprocess.run(["mcs", "-out:" + exe, "-r:" + CECIL, source], check=True, capture_output=True)
            skip = subprocess.run(["mono", exe, dll, "skip-settings"], capture_output=True, text=True)
            self.assertEqual(skip.returncode, 0, skip.stderr)
            run = subprocess.run(["mono", exe, dll], env=dict(os.environ, MONO_PATH=folder), capture_output=True, text=True)
            self.assertEqual((run.returncode, run.stdout.strip()), (0, "compiled"), run.stderr)


if __name__ == "__main__":
    unittest.main()
