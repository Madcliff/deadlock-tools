using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

/// <summary>
/// Battle timing harness (DLL page / `dll mechanics --performance-log on`). Off unless
/// StreamingAssets/deadlock-mechanics.txt has the line "performance_log on".
///
/// InjectPerformanceLog (scripts/merge_custom_modules.cs) calls Frame at the start of BattleSimulation.Update, Close at
/// the end of BattleSimulation.OnDestroy, and wraps the measured methods in Begin / End. It only reads clocks, counters
/// and the missile list: no game state or RNG is touched.
///
/// One CSV row is written per battle phase per round, to deadlock-performance-*.csv beside output_log.txt.
/// Section times are inclusive and nest (pcm_detect is part of missile_tick, which is part of sim_tick): do not add
/// them up. Recursive calls (an override calling its base) count once.
/// </summary>
public static class CustomPerformanceLog
{
    public const int SectionCount = 15;
    private const int BucketsPerMs = 4;                      // frame-time histogram: 0.25 ms buckets
    private const int BucketCount = 4000;                    // up to 1000 ms; slower frames land in the last bucket

    private static readonly bool Enabled = ReadEnabled();
    private static readonly int[] depth = new int[SectionCount];
    private static readonly int[] calls = new int[SectionCount];
    private static readonly long[] total = new long[SectionCount];
    private static readonly long[] longest = new long[SectionCount];
    private static readonly int[] histogram = new int[BucketCount];

    // Obfuscated properties: MissileManager.AACOIJLPOEM = AllMissiles, BattleManager.NNGFKFOKECP = GamePhase, BattleManager.PCFKLFGBAHP = Round.
    private static string path;
    private static bool failed;
    private static BattleManager battle;
    private static MissileManager missiles;
    private static int searchCountdown;
    private static long lastFrame;                           // 0 = no frame yet in this battle
    private static string phase;
    private static int round;
    private static int frames;
    private static long elapsed;
    private static long longestFrame;
    private static int peakMissiles;
    private static int collections;

    private static bool ReadEnabled()
    {
        try
        {
            string options = Path.Combine(Application.streamingAssetsPath, "deadlock-mechanics.txt");
            return File.Exists(options) && Array.IndexOf(File.ReadAllLines(options), "performance_log on") >= 0;
        }
        catch (Exception) { return false; }
    }

    /// <summary>Start of a measured call: its start time, or 0 when it is not the outermost one (or logging is off).</summary>
    public static long Begin(int section)
    {
        if (!Enabled) return 0;
        depth[section]++;
        return depth[section] == 1 ? Stopwatch.GetTimestamp() : 0;
    }

    public static void End(int section, long start)
    {
        if (!Enabled) return;
        if (depth[section] > 0) depth[section]--;
        if (start == 0) return;
        long time = Stopwatch.GetTimestamp() - start;
        calls[section]++;
        total[section] += time;
        if (time > longest[section]) longest[section] = time;
    }

    /// <summary>Once per rendered frame. simulationState is BattleSimulation's state (0 = not simulating).</summary>
    public static void Frame(int simulationState)
    {
        if (!Enabled || failed) return;
        try
        {
            long now = Stopwatch.GetTimestamp();
            FindManagers();
            if (lastFrame != 0)
            {
                long time = now - lastFrame;
                frames++;
                elapsed += time;
                if (time > longestFrame) longestFrame = time;
                int bucket = (int)(Milliseconds(time) * BucketsPerMs);
                histogram[bucket < BucketCount ? bucket : BucketCount - 1]++;
                if (missiles != null && missiles.AACOIJLPOEM != null && missiles.AACOIJLPOEM.Count > peakMissiles)
                    peakMissiles = missiles.AACOIJLPOEM.Count;
            }
            string nowPhase = simulationState != 0 ? "Simulation" : battle != null ? battle.NNGFKFOKECP.ToString() : "Loading";
            int nowRound = battle != null ? battle.PCFKLFGBAHP : 0;
            if (phase != nowPhase || round != nowRound)
            {
                WriteRow();
                Reset();
                phase = nowPhase;
                round = nowRound;
                now = Stopwatch.GetTimestamp();              // leave the file write out of the next frame
            }
            Array.Clear(depth, 0, SectionCount);             // a measured call that threw never reached End
            lastFrame = now;
        }
        catch (Exception error) { Fail(error); }
    }

    /// <summary>The battle scene is going away: write the last phase.</summary>
    public static void Close()
    {
        if (!Enabled || failed) return;
        try { WriteRow(); }
        catch (Exception error) { Fail(error); }
        Reset();
        phase = null;
        path = null;                                         // one file per battle
        lastFrame = 0;
        battle = null;
        missiles = null;
        searchCountdown = 0;
    }

    private static void Fail(Exception error)
    {
        failed = true;
        UnityEngine.Debug.LogError("Performance log stopped: " + error);
    }

    private static void FindManagers()
    {
        if (battle != null && missiles != null) return;
        if (searchCountdown-- > 0) return;                   // scene searches are slow: at most one every 60 frames
        searchCountdown = 60;
        if (battle == null) battle = UnityEngine.Object.FindObjectOfType(typeof(BattleManager)) as BattleManager;
        if (missiles == null) missiles = UnityEngine.Object.FindObjectOfType(typeof(MissileManager)) as MissileManager;
    }

    private static void Reset()
    {
        Array.Clear(calls, 0, SectionCount);
        Array.Clear(total, 0, SectionCount);
        Array.Clear(longest, 0, SectionCount);
        Array.Clear(histogram, 0, BucketCount);
        frames = 0;
        elapsed = 0;
        longestFrame = 0;
        peakMissiles = 0;
        collections = GC.CollectionCount(0);
    }

    private static double Milliseconds(long time)
    {
        return time * 1000.0 / Stopwatch.Frequency;
    }

    /// <summary>Upper edge of the histogram bucket holding this share of the frames.</summary>
    private static double Percentile(double share)
    {
        int wanted = (int)Math.Ceiling(frames * share);
        int seen = 0;
        for (int i = 0; i < BucketCount; i++)
        {
            seen += histogram[i];
            if (seen >= wanted) return (i + 1) / (double)BucketsPerMs;
        }
        return BucketCount / (double)BucketsPerMs;
    }

    private static string Number(double value)
    {
        return value.ToString("0.###", CultureInfo.InvariantCulture);
    }

    /// <summary>Process and engine memory, read once per row (the object counts allocate one array each).
    /// -1 where the runtime does not report a value.</summary>
    private static void AppendMemory(StringBuilder text)
    {
        double privateMb = -1, virtualMb = -1, unityMb = -1, monoMb = -1;
        int gameObjects = -1, ships = -1;
        try
        {
            using (Process process = Process.GetCurrentProcess())
            {
                privateMb = process.PrivateMemorySize64 / 1048576.0;
                virtualMb = process.VirtualMemorySize64 / 1048576.0;
            }
        }
        catch (Exception) { }
        try
        {
            unityMb = UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong() / 1048576.0;
            monoMb = UnityEngine.Profiling.Profiler.GetMonoHeapSizeLong() / 1048576.0;
        }
        catch (Exception) { }
        try
        {
            gameObjects = Resources.FindObjectsOfTypeAll(typeof(GameObject)).Length;
            ships = Resources.FindObjectsOfTypeAll(typeof(ShipInfo)).Length;      // includes dead ships kept as wrecks
        }
        catch (Exception) { }
        text.Append(',').Append(Number(privateMb)).Append(',').Append(Number(virtualMb));
        text.Append(',').Append(Number(unityMb)).Append(',').Append(Number(monoMb));
        text.Append(',').Append(gameObjects.ToString(CultureInfo.InvariantCulture));
        text.Append(',').Append(ships.ToString(CultureInfo.InvariantCulture));
    }

    private static string SectionName(int section)
    {
        switch (section)
        {
            case 0: return "sim_tick";
            case 1: return "ship_tick";
            case 2: return "turret_tick";
            case 3: return "missile_tick";
            case 4: return "pcm_detect";
            case 5: return "flak_tick";
            case 6: return "missile_spawn";
            case 7: return "missile_update";
            case 8: return "projectile_update";
            case 9: return "recorder_update";
            case 10: return "sim_orders";
            case 11: return "sim_executors";
            case 12: return "sim_late_executors";
            case 13: return "sim_tick_event";
            default: return "sim_tick_end";
        }
    }

    private static void WriteRow()
    {
        if (phase == null || frames == 0) return;
        StringBuilder text = new StringBuilder();
        if (path == null)
        {
            string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss", CultureInfo.InvariantCulture);
            path = Path.Combine(Application.persistentDataPath, "deadlock-performance-" + stamp + ".csv");
            text.Append("round,phase,seconds,frames,median_ms,p95_ms,max_ms,peak_missiles,gc_collections,heap_mb");
            text.Append(",private_mb,virtual_mb,unity_reserved_mb,mono_reserved_mb,game_objects,ship_objects");
            for (int i = 0; i < SectionCount; i++)
            {
                string name = SectionName(i);
                text.Append(',').Append(name).Append("_calls,").Append(name).Append("_ms,").Append(name).Append("_max_ms");
            }
            text.Append('\n');
            UnityEngine.Debug.Log("Performance log: " + path);
        }
        text.Append(round.ToString(CultureInfo.InvariantCulture)).Append(',').Append(phase);
        text.Append(',').Append(Number(Milliseconds(elapsed) / 1000.0));
        text.Append(',').Append(frames.ToString(CultureInfo.InvariantCulture));
        text.Append(',').Append(Number(Percentile(0.5)));
        text.Append(',').Append(Number(Percentile(0.95)));
        text.Append(',').Append(Number(Milliseconds(longestFrame)));
        text.Append(',').Append(peakMissiles.ToString(CultureInfo.InvariantCulture));
        text.Append(',').Append((GC.CollectionCount(0) - collections).ToString(CultureInfo.InvariantCulture));
        text.Append(',').Append(Number(GC.GetTotalMemory(false) / 1048576.0));
        AppendMemory(text);
        for (int i = 0; i < SectionCount; i++)
        {
            text.Append(',').Append(calls[i].ToString(CultureInfo.InvariantCulture));
            text.Append(',').Append(Number(Milliseconds(total[i])));
            text.Append(',').Append(Number(Milliseconds(longest[i])));
        }
        text.Append('\n');
        File.AppendAllText(path, text.ToString());
    }
}
