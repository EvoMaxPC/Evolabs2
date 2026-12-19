namespace Evo.Core.System;

/// <summary>Acceso sincrónico a entradas de arranque BCD ({current}, {globalsettings}, {bootmgr}).</summary>
public interface IBcdAccessor
{
    string? GetValue(string entry, string element);

    void SetValue(string entry, string element, string value);

    void DeleteValue(string entry, string element);
}
