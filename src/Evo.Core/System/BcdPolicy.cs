using Evo.Core.Actions;
namespace Evo.Core.System;

/// <summary>Tabla compilada de entradas BCD permitidas.</summary>
/// <remarks>
/// Evidencia del pin: atlas Toggles/Boot/*.ps1 (AdvancedBootOptions, AutomaticRepair, BootLogo,
/// HighestMode, KernelParameters, NewBootMenu, SpinningAnimations) con bcdedit /set {current}|{globalsettings}
/// sobre bootstatuspolicy, bootmenupolicy, advancedoptions, custom:16000067/69, highestmode, optionsedit;
/// atlas Scripts/Tweaks/qol/bcdedit-tweaks.psd1:6-8 (/timeout 10 + /set bootmenupolicy legacy);
/// atlas Atlas.InstallState.psm1:1462 /enum {globalsettings}; winutil tools/autounattend.xml:527
/// bcdedit /set {bootmgr} timeout 0; winutil config/feature.json:103,114 bootmenupolicy legacy/standard;
/// atlas SafeMode.ps1 53-65 (/enum {current}) y 155-181 (/set|/deletevalue safeboot/safebootalternateshell).
/// </remarks>
public static class BcdPolicy
{
    public const string Entry = "{current}";

    private static readonly HashSet<string> AllowedEntries = new(StringComparer.OrdinalIgnoreCase)
    {
        "{current}",
        "{globalsettings}",
        "{bootmgr}",
    };

    private enum ValueKind
    {
        Enum,
        Boolean,
        Integer,
    }

    private sealed record PolicyEntry(ValueKind Kind, HashSet<string>? AllowedValues);

    private static readonly Dictionary<string, PolicyEntry> Table = new(StringComparer.OrdinalIgnoreCase)
    {
        ["{current}|safeboot"] = new(ValueKind.Enum, new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "minimal", "network" }),
        ["{current}|safebootalternateshell"] = new(ValueKind.Boolean, null),
        ["{current}|bootstatuspolicy"] = new(ValueKind.Enum, new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "IgnoreAllFailures", "DisplayAllFailures" }),
        ["{current}|bootmenupolicy"] = new(ValueKind.Enum, new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "legacy", "standard" }),
        ["{globalsettings}|advancedoptions"] = new(ValueKind.Boolean, null),
        ["{globalsettings}|optionsedit"] = new(ValueKind.Boolean, null),
        ["{globalsettings}|highestmode"] = new(ValueKind.Boolean, null),
        ["{globalsettings}|custom:16000067"] = new(ValueKind.Boolean, null),
        ["{globalsettings}|custom:16000069"] = new(ValueKind.Boolean, null),
        ["{bootmgr}|timeout"] = new(ValueKind.Integer, null),
    };

    private static string Key(string entry, string element) => $"{entry}|{element}";

    public static bool IsEntryAllowed(string entry) =>
        !string.IsNullOrWhiteSpace(entry) && AllowedEntries.Contains(entry.Trim());

    public static bool IsElementAllowed(string entry, string element) =>
        !string.IsNullOrWhiteSpace(entry) && !string.IsNullOrWhiteSpace(element) && Table.ContainsKey(Key(entry.Trim(), element.Trim()));

    // Compatibilidad: IsElementAllowed(element) asume {current}
    public static bool IsElementAllowed(string element) => IsElementAllowed(Entry, element);

    public static bool IsValueAllowed(string entry, string element, string value)
    {
        if (string.IsNullOrWhiteSpace(entry) || string.IsNullOrWhiteSpace(element) || string.IsNullOrWhiteSpace(value))
            return false;
        var k = Key(entry.Trim(), element.Trim());
        if (!Table.TryGetValue(k, out var policy))
            return false;
        var v = value.Trim();
        return policy.Kind switch
        {
            ValueKind.Enum => policy.AllowedValues!.Contains(v),
            ValueKind.Boolean => IsBooleanValue(v),
            ValueKind.Integer => IsIntegerValue(v),
            _ => false,
        };
    }

    // Compatibilidad
    public static bool IsValueAllowed(string element, string value) => IsValueAllowed(Entry, element, value);

    public static bool AreEquivalent(string entry, string element, string a, string b)
    {
        if (string.IsNullOrWhiteSpace(entry) || string.IsNullOrWhiteSpace(element) || a is null || b is null)
            return false;
        var k = Key(entry.Trim(), element.Trim());
        if (!Table.TryGetValue(k, out var policy))
            return string.Equals(a.Trim(), b.Trim(), StringComparison.OrdinalIgnoreCase);
        var av = a.Trim();
        var bv = b.Trim();
        return policy.Kind switch
        {
            ValueKind.Boolean => IsBooleanValue(av) && IsBooleanValue(bv) && AreBooleanEquivalent(av, bv),
            ValueKind.Integer => AreIntegerEquivalent(av, bv),
            ValueKind.Enum => string.Equals(av, bv, StringComparison.OrdinalIgnoreCase),
            _ => string.Equals(av, bv, StringComparison.OrdinalIgnoreCase),
        };
    }

    private static bool IsBooleanValue(string v) =>
        string.Equals(v, "yes", StringComparison.OrdinalIgnoreCase) ||
        string.Equals(v, "true", StringComparison.OrdinalIgnoreCase);

    private static bool AreBooleanEquivalent(string a, string b) =>
        IsBooleanValue(a) && IsBooleanValue(b);

    private static bool IsIntegerValue(string v)
    {
        if (v.Length < 1 || v.Length > 5) return false;
        foreach (var c in v)
            if (c < '0' || c > '9')
                return false;
        return true;
    }

    public static string? Validate(string entry, string element, BcdOperation operation, string? value)
    {
        if (!IsEntryAllowed(entry))
        {
            return $"La entrada BCD '{entry}' no está permitida.";
        }

        if (!IsElementAllowed(entry, element))
        {
            return $"El elemento BCD '{element}' no está permitido para la entrada '{entry}'.";
        }

        if (operation == BcdOperation.Set)
        {
            if (value is null || !IsValueAllowed(entry, element, value))
            {
                return $"El valor BCD '{value}' para el elemento '{element}' no está permitido.";
            }
        }
        else
        {
            if (value is not null)
            {
                return $"El elemento BCD '{element}' no está permitido para borrado con valor.";
            }
        }

        return null;
    }

    private static bool AreIntegerEquivalent(string a, string b)
    {
        if (!IsIntegerValue(a) || !IsIntegerValue(b))
            return string.Equals(a, b, StringComparison.OrdinalIgnoreCase);
        // Comparar numéricamente (ignora ceros a la izquierda)
        if (!int.TryParse(a, out var ai)) return false;
        if (!int.TryParse(b, out var bi)) return false;
        return ai == bi;
    }
}
