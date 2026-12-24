"""Battle performance log: the mechanics option, the module's logic against stub Unity types, and the injected hooks.

The C# tests need mono and mcs; the hook test also needs the vanilla Managed folder from regression_inputs.json and
the Mono.Cecil build_custom_modules.sh uses."""
import csv, glob, json, os, shutil, subprocess, sys, tempfile, unittest

from deadlock_tools import mechanics

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MODULE = os.path.join(ROOT, "dll_modules", "CustomPerformanceLog.cs")
MONO = shutil.which("mono") and shutil.which("mcs")


def managed():
    path = os.path.join(HERE, "regression_inputs.json")
    if not os.path.isfile(path): return None
    with open(path) as stream: folder = json.load(stream).get("managed")
    return folder if folder and os.path.isfile(os.path.join(folder, "Assembly-CSharp.dll")) else None


STUBS = r"""
using System; using System.Collections.Generic; using System.Threading; using UnityEngine;
namespace UnityEngine {
  public class Object { public static Object FindObjectOfType(Type t) { return (Object)Activator.CreateInstance(t); } }
  public class GameObject : Object {}
  public static class Resources { public static Object[] FindObjectsOfTypeAll(Type t) { return new Object[t == typeof(GameObject) ? 5 : 2]; } }
  public static class Application { public static string streamingAssetsPath = Environment.GetEnvironmentVariable("PERF_DIR");
                                    public static string persistentDataPath = streamingAssetsPath; }
  public static class Debug { public static void Log(object o) {} public static void LogError(object o) { Console.Error.WriteLine(o); } }
}
namespace UnityEngine.Profiling {
  public static class Profiler { public static long GetTotalReservedMemoryLong() { return 3 << 20; } public static long GetMonoHeapSizeLong() { return 2 << 20; } }
}
public class ShipInfo : UnityEngine.Object {}
public enum Phase { None, Planning = 6, CommandExecution = 8 }
public class BattleManager : UnityEngine.Object { public static Phase P = Phase.Planning; public Phase NNGFKFOKECP { get { return P; } } public int PCFKLFGBAHP { get { return 3; } } }
public class MissileManager : UnityEngine.Object { public List<int> AACOIJLPOEM = new List<int>(new int[7]); }
static class Driver {
  static void Main() {
    CustomPerformanceLog.Frame(0);                             // planning
    for (int i = 0; i < 3; i++) { Thread.Sleep(5); CustomPerformanceLog.Frame(0); }
    CustomPerformanceLog.Frame(2);                             // simulation starts
    for (int i = 0; i < 4; i++) {
      long orders = CustomPerformanceLog.Begin(10); CustomPerformanceLog.End(10, orders);
      long sim = CustomPerformanceLog.Begin(0), outer = CustomPerformanceLog.Begin(3), inner = CustomPerformanceLog.Begin(3);
      Thread.Sleep(10);
      CustomPerformanceLog.End(3, inner); CustomPerformanceLog.End(3, outer); CustomPerformanceLog.End(0, sim);
      CustomPerformanceLog.Begin(4);                           // a call that threw: End never runs
      CustomPerformanceLog.Frame(3);
    }
    long pcm = CustomPerformanceLog.Begin(4); CustomPerformanceLog.End(4, pcm);
    BattleManager.P = Phase.CommandExecution;
    CustomPerformanceLog.Frame(0);                             // replay
    Thread.Sleep(2); CustomPerformanceLog.Frame(0);
    CustomPerformanceLog.Close();
  }
}
"""

JIT = r"""
using System; using System.Linq; using System.Reflection; using System.Reflection.Emit;
static class Jit {
  static void Main(string[] a) {
    var all = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
    var dll = Assembly.LoadFrom(a[0]);
    // control: a method that adds two values from an empty stack must be refused, or this check proves nothing
    var bad = AppDomain.CurrentDomain.DefineDynamicAssembly(new AssemblyName("bad"), AssemblyBuilderAccess.Run).DefineDynamicModule("bad").DefineType("Bad");
    var il = bad.DefineMethod("M", MethodAttributes.Public | MethodAttributes.Static).GetILGenerator();
    il.Emit(OpCodes.Add); il.Emit(OpCodes.Pop); il.Emit(OpCodes.Ret);
    try { bad.CreateType().GetMethod("M").MethodHandle.GetFunctionPointer(); throw new Exception("invalid IL was accepted"); }
    catch (InvalidProgramException) {}
    foreach (var spec in a.Skip(1)) {
      var p = spec.Split(':');
      dll.GetType(p[0], true).GetMethods(all).Single(m => m.Name == p[1]).MethodHandle.GetFunctionPointer();      // compiles it
      Console.WriteLine("ok " + spec);
    }
  }
}
"""
HOOKED = ["BlackLab.WEGO.BattleSimulation:EMMIMKAJMCB", "BlackLab.WEGO.BattleSimulation:Update", "BlackLab.WEGO.BattleSimulation:OnDestroy",
          "ShipInfo:Tick", "TurretBattery:Tick", "Missile:Tick", "MultiSplitMissile:Tick", "PCMDetector:Detect", "FlakField:Tick",
          "MissileManager:SpawnMissile", "Missile:Update", "MultiSplitMissile:Update", "ProjectileManager:Update", "RecorderAgent:Update",
          "CustomPerformanceLog:Frame", "CustomPerformanceLog:WriteRow", "CustomPerformanceLog:AppendMemory",
          "RecorderAgent:UnloadRoundsIfOverMaximum", "RecorderAgent:get_MaxPreloadedRounds", "CustomReplayMemory:PreloadedRounds"]


class Option(unittest.TestCase):
    def test_replay_rounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, mechanics.FILE)
            self.assertEqual(mechanics.read(path)["replay_preloaded_rounds"], 2)
            for bad in (0, 11, True, 2.0):
                with self.assertRaises(ValueError): mechanics.write(path, {"replay_preloaded_rounds": bad})
            run = subprocess.run([sys.executable, "-m", "deadlock_tools", "dll", "mechanics", "-o", tmp, "--replay-preloaded-rounds", "3"],
                                 cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            with open(os.path.join(tmp, "bundles", mechanics.FILE)) as stream:
                self.assertIn("replay_preloaded_rounds 3", stream.read().splitlines())    # the exact line the module parses
            self.assertEqual(mechanics.read(os.path.join(tmp, "bundles", mechanics.FILE))["replay_preloaded_rounds"], 3)

    def test_replay_module_reads_line(self):
        if not MONO: self.skipTest("needs mono and mcs")
        driver = r"""namespace UnityEngine { public static class Application { public static string streamingAssetsPath = System.Environment.GetEnvironmentVariable("PERF_DIR"); } }
static class D { static void Main() { System.Console.Write(CustomReplayMemory.PreloadedRounds(4)); } }"""
        for text, expected in (("replay_preloaded_rounds 2\n", "2"), ("replay_preloaded_rounds 0\n", "4"), ("", "4")):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "d.cs"), "w") as stream: stream.write(driver)
                with open(os.path.join(tmp, mechanics.FILE), "w") as stream: stream.write(text)
                exe = os.path.join(tmp, "d.exe")
                subprocess.run(["mcs", "-out:" + exe, os.path.join(ROOT, "dll_modules", "CustomReplayMemory.cs"), os.path.join(tmp, "d.cs")],
                               check=True, capture_output=True)
                run = subprocess.run(["mono", exe], env=dict(os.environ, PERF_DIR=tmp), capture_output=True, text=True)
                self.assertEqual(run.stdout, expected, run.stderr)

    def test_default_off_and_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, mechanics.FILE)
            self.assertFalse(mechanics.read(path)["performance_log"])
            run = subprocess.run([sys.executable, "-m", "deadlock_tools", "dll", "mechanics", "-o", tmp, "--performance-log", "on"],
                                 cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            with open(os.path.join(tmp, "bundles", mechanics.FILE)) as stream:
                self.assertIn("performance_log on", stream.read().splitlines())      # the exact line the module looks for


@unittest.skipUnless(MONO, "needs mono and mcs")
class Module(unittest.TestCase):
    def run_module(self, setting):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "stubs.cs"), "w") as stream: stream.write(STUBS)
            exe = os.path.join(tmp, "driver.exe")
            subprocess.run(["mcs", "-out:" + exe, MODULE, os.path.join(tmp, "stubs.cs")], check=True, capture_output=True)
            with open(os.path.join(tmp, mechanics.FILE), "w") as stream: stream.write("performance_log %s\n" % setting)
            run = subprocess.run(["mono", exe], env=dict(os.environ, PERF_DIR=tmp), capture_output=True, text=True)
            self.assertEqual((run.returncode, run.stderr), (0, ""))
            files = glob.glob(os.path.join(tmp, "deadlock-performance-*.csv"))
            if not files: return []
            with open(files[0]) as stream: return list(csv.DictReader(stream))

    def test_rows_per_phase(self):
        rows = self.run_module("on")
        self.assertEqual([r["phase"] for r in rows], ["Planning", "Simulation", "CommandExecution"])
        self.assertTrue(all(None not in r and None not in r.values() for r in rows))     # header matches the columns
        planning, sim, replay = rows
        self.assertEqual((sim["round"], sim["peak_missiles"]), ("3", "7"))
        self.assertEqual(sim["missile_tick_calls"], "4")                    # the nested base call is not counted twice
        self.assertGreaterEqual(float(sim["missile_tick_ms"]), 40)
        self.assertLess(float(sim["missile_tick_ms"]), 400)
        self.assertEqual(sim["pcm_detect_calls"], "1")                      # still counted after calls that threw
        self.assertEqual(planning["sim_tick_calls"], "0")
        self.assertEqual((sim["sim_orders_calls"], sim["sim_tick_end_calls"]), ("4", "0"))
        self.assertEqual((sim["game_objects"], sim["ship_objects"], sim["unity_reserved_mb"], sim["mono_reserved_mb"]), ("5", "2", "3", "2"))
        self.assertGreater(float(sim["private_mb"]), 0)
        self.assertLessEqual(float(sim["median_ms"]), float(sim["p95_ms"]))

    def test_off_writes_nothing(self):
        self.assertEqual(self.run_module("off"), [])


@unittest.skipUnless(MONO and managed(), "needs mono, mcs and the vanilla Managed folder")
class Hooks(unittest.TestCase):
    def test_merged_methods_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "Managed"); shutil.copytree(managed(), folder)
            dll = os.path.join(folder, "Assembly-CSharp.dll"); out = os.path.join(tmp, "out.dll")
            build = subprocess.run(["bash", os.path.join(ROOT, "scripts", "build_custom_modules.sh"), managed(), dll, out],
                                   capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
            self.assertIn("Hooked the battle performance log into 12 methods", build.stdout)
            self.assertIn("Hooked the replay round limit into ", build.stdout)
            self.assertIn("UnloadRoundsIfOverMaximum", build.stdout)
            os.replace(out, dll)
            for name in os.listdir(folder):                      # the system Mono only runs with its own framework
                if name == "mscorlib.dll" or name.startswith(("System.", "Mono.")): os.remove(os.path.join(folder, name))
            source = os.path.join(tmp, "jit.cs"); exe = os.path.join(tmp, "jit.exe")
            with open(source, "w") as stream: stream.write(JIT)
            subprocess.run(["mcs", "-out:" + exe, source], check=True, capture_output=True)
            # the JIT rejects invalid IL (bad stack, branch or type)
            run = subprocess.run(["mono", exe, dll, *HOOKED], env=dict(os.environ, MONO_PATH=folder), capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(run.stdout.count("ok "), len(HOOKED))


if __name__ == "__main__":
    unittest.main()
