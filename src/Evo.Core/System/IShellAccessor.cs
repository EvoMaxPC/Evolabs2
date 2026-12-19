namespace Evo.Core.System;

/// <summary>Resultado de intentar parar un proceso del shell.</summary>
public enum ShellStopOutcome
{
    NotRunning,
    Stopped,
    DidNotStop,
}

/// <summary>Acceso sincrónico al shell de Windows.</summary>
public interface IShellAccessor
{
    bool IsElevated { get; }

    int CurrentSessionId { get; }

    ShellStopOutcome StopProcess(string processName, int sessionId, TimeSpan waitForExit);

    bool WaitForShell(int sessionId, TimeSpan timeout);

    void StartExplorer(int sessionId);
}
