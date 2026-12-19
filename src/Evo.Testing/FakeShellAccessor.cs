using Evo.Core.System;

namespace Evo.Testing;

/// <summary>Doble en memoria para <see cref="IShellAccessor"/>.</summary>
public sealed class FakeShellAccessor : IShellAccessor
{
    public bool IsElevated { get; set; }

    public int CurrentSessionId { get; set; } = 1;

    public bool AutoRelaunchExplorer { get; set; } = true;

    public bool ExplorerStartsOnLaunch { get; set; } = true;

    public HashSet<string> StubbornProcesses { get; } = new(StringComparer.OrdinalIgnoreCase);

    public bool ThrowOnStop { get; set; }

    public List<(string Name, int SessionId)> Running { get; } = [];

    public List<string> Calls { get; } = [];

    public FakeShellAccessor()
    {
        Running.Add(("explorer", 1));
        Running.Add(("ShellExperienceHost", 1));
        Running.Add(("explorer", 2));
    }

    public ShellStopOutcome StopProcess(string processName, int sessionId, TimeSpan waitForExit)
    {
        Calls.Add($"Stop:{processName}:{sessionId}");

        if (ThrowOnStop)
        {
            throw new InvalidOperationException($"Fallo simulado al parar {processName}.");
        }

        if (StubbornProcesses.Contains(processName))
        {
            return ShellStopOutcome.DidNotStop;
        }

        var idx = Running.FindIndex(x => string.Equals(x.Name, processName, StringComparison.OrdinalIgnoreCase) && x.SessionId == sessionId);
        if (idx < 0)
        {
            return ShellStopOutcome.NotRunning;
        }

        Running.RemoveAt(idx);

        if (string.Equals(processName, "explorer", StringComparison.OrdinalIgnoreCase) && AutoRelaunchExplorer && ExplorerStartsOnLaunch)
        {
            Running.Add(("explorer", sessionId));
        }

        return ShellStopOutcome.Stopped;
    }

    public bool WaitForShell(int sessionId, TimeSpan timeout)
    {
        Calls.Add($"Wait:{sessionId}:{timeout}");
        return Running.Exists(x => string.Equals(x.Name, "explorer", StringComparison.OrdinalIgnoreCase) && x.SessionId == sessionId);
    }

    public void StartExplorer(int sessionId)
    {
        Calls.Add($"Start:{sessionId}");
        if (ExplorerStartsOnLaunch)
        {
            if (!Running.Exists(x => string.Equals(x.Name, "explorer", StringComparison.OrdinalIgnoreCase) && x.SessionId == sessionId))
            {
                Running.Add(("explorer", sessionId));
            }
        }
    }
}
