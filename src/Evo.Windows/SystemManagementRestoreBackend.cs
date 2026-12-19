using System.Management;
using System.Runtime.InteropServices;

namespace Evo.Windows;

/// <summary>Implementación WMI con System.Management.</summary>
public sealed class SystemManagementRestoreBackend : ISystemRestoreBackend
{
    public bool IsReachable()
    {
        try
        {
            using var searcher = new ManagementObjectSearcher(@"root\default", "SELECT SequenceNumber FROM SystemRestore");
            using var results = searcher.Get();
            foreach (ManagementObject _ in results)
            {
                break;
            }

            return true;
        }
        catch (ManagementException)
        {
            return false;
        }
        catch (COMException)
        {
            return false;
        }
        catch (UnauthorizedAccessException)
        {
            return false;
        }
        catch (InvalidOperationException)
        {
            return false;
        }
        catch (NotSupportedException)
        {
            return false;
        }
        catch (NotImplementedException)
        {
            return false;
        }
    }

    public uint CreateRestorePoint(string description, uint restorePointType, uint eventType)
    {
        using var managementClass = new ManagementClass(@"root\default", "SystemRestore", null);
        using var inParams = managementClass.GetMethodParameters("CreateRestorePoint");
        inParams["Description"] = description;
        inParams["RestorePointType"] = restorePointType;
        inParams["EventType"] = eventType;
        using var outParams = managementClass.InvokeMethod("CreateRestorePoint", inParams, null);
        var returnValue = outParams["ReturnValue"];
        return Convert.ToUInt32(returnValue);
    }

    public IReadOnlyList<RestorePointInfo> ListRestorePoints()
    {
        var list = new List<RestorePointInfo>();
        try
        {
            using var searcher = new ManagementObjectSearcher(@"root\default", "SELECT SequenceNumber, Description FROM SystemRestore");
            using var results = searcher.Get();
            foreach (ManagementObject obj in results)
            {
                object? seqObj = obj["SequenceNumber"];
                object? descObj = obj["Description"];
                uint seq = seqObj is null ? 0 : Convert.ToUInt32(seqObj);
                string desc = descObj as string ?? string.Empty;
                list.Add(new RestorePointInfo(seq, desc));
            }
        }
        catch (ManagementException)
        {
            return list;
        }
        catch (COMException)
        {
            return list;
        }
        catch (UnauthorizedAccessException)
        {
            return list;
        }

        return list;
    }
}
