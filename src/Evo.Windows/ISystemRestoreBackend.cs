namespace Evo.Windows;

/// <summary>Información de un punto de restauración existente.</summary>
public sealed record RestorePointInfo(uint SequenceNumber, string Description);

/// <summary>Backend WMI para System Restore.</summary>
public interface ISystemRestoreBackend
{
    bool IsReachable();

    uint CreateRestorePoint(string description, uint restorePointType, uint eventType);

    IReadOnlyList<RestorePointInfo> ListRestorePoints();
}
