namespace Evo.Core.System;

/// <summary>Política de una operación de shell.</summary>
public sealed record ShellOperationPolicy(string Name, IReadOnlyList<string> Processes, bool RestoreShell);

/// <summary>
/// Tabla compilada de operaciones de shell permitidas.
/// </summary>
/// <remarks>
/// Tabla basada en Atlas Invoke-AtlasUserShellRefresh.ps1 y WinUtil Invoke-WinUtilExplorerUpdate.ps1:37-38;
/// las otras operaciones del pin de Atlas (SearchShellRefresh, StartMenuRefresh, ExplorerAndSettingsRefresh, AppxQuiesce)
/// no se incluyen porque ninguna capacidad las usa todavía.
/// </remarks>
public static class ShellPolicy
{
    public static readonly TimeSpan StopWait = TimeSpan.FromSeconds(5);

    public static readonly TimeSpan RecoveryWait = TimeSpan.FromSeconds(5);

    public static readonly TimeSpan RelaunchWait = TimeSpan.FromSeconds(15);

    private static readonly Dictionary<string, ShellOperationPolicy> Table = new()
    {
        ["ShellRefresh"] = new ShellOperationPolicy("ShellRefresh", ["ShellExperienceHost", "explorer"], true),
        ["ExplorerRefresh"] = new ShellOperationPolicy("ExplorerRefresh", ["explorer"], true),
    };

    public static IReadOnlyDictionary<string, ShellOperationPolicy> Operations => Table;

    public static bool TryGet(string? operation, out ShellOperationPolicy policy)
    {
        if (string.IsNullOrEmpty(operation))
        {
            policy = null!;
            return false;
        }

        return Table.TryGetValue(operation, out policy!);
    }

    public static string? Validate(string? operation)
    {
        if (TryGet(operation, out _))
        {
            return null;
        }

        return $"Operación de shell no permitida: {operation}";
    }
}
