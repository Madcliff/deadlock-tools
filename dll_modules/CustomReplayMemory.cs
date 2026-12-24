using System;
using System.IO;
using UnityEngine;

/// <summary>
/// How many battle replay rounds stay loaded in memory (DLL page / `dll mechanics --replay-preloaded-rounds N`).
/// StreamingAssets/deadlock-mechanics.txt line "replay_preloaded_rounds N", 1–10. Without the line the game's own value
/// (RecorderAgent.maxPreloadedRounds, 4) stays.
///
/// InjectReplayMemory (scripts/merge_custom_modules.cs) sets RecorderAgent.maxPreloadedRounds to PreloadedRounds(its
/// value) at the start of RecorderAgent.UnloadRoundsIfOverMaximum and get_MaxPreloadedRounds. The game unloads a round
/// only after it is saved to ReplayStorageTemp, never rounds 0 and 1 or the latest one, and reloads an unloaded round
/// from disk when it is replayed.
/// </summary>
public static class CustomReplayMemory
{
    private static readonly int Rounds = ReadRounds();

    private static int ReadRounds()
    {
        try
        {
            string options = Path.Combine(Application.streamingAssetsPath, "deadlock-mechanics.txt");
            if (!File.Exists(options)) return 0;
            foreach (string line in File.ReadAllLines(options))
            {
                string text = line.Trim();
                if (!text.StartsWith("replay_preloaded_rounds ", StringComparison.Ordinal)) continue;
                int value;
                if (int.TryParse(text.Substring(24).Trim(), out value) && value >= 1 && value <= 10) return value;
            }
        }
        catch (Exception) { }
        return 0;
    }

    /// <summary>The configured round count, or the game's own when none is set.</summary>
    public static int PreloadedRounds(int current)
    {
        return Rounds > 0 ? Rounds : current;
    }
}
