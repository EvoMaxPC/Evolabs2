using Evo.Core.System;

namespace Evo.Testing;

public sealed class FakeBcdAccessor : IBcdAccessor
{
    // Almacenamiento por (entry, element) case-insensitive
    private readonly Dictionary<string, Dictionary<string, string>> _store = new(StringComparer.OrdinalIgnoreCase);

    public int MutationCount { get; private set; }

    public List<string> Log { get; } = [];

    public bool ThrowOnSet { get; set; }

    public FakeBcdAccessor Seed(string element, string value) => Seed("{current}", element, value);

    public FakeBcdAccessor Seed(string entry, string element, string value)
    {
        if (!_store.TryGetValue(entry, out var inner))
        {
            inner = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            _store[entry] = inner;
        }
        inner[element] = value;
        return this;
    }

    public string? GetValue(string entry, string element)
    {
        Log.Add($"Get:{entry}:{element}");
        if (_store.TryGetValue(entry, out var inner) && inner.TryGetValue(element, out var v))
            return v;
        return null;
    }

    public void SetValue(string entry, string element, string value)
    {
        Log.Add($"Set:{entry}:{element}={value}");
        if (ThrowOnSet)
            throw new InvalidOperationException("Fallo al escribir BCD.");
        if (!_store.TryGetValue(entry, out var inner))
        {
            inner = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            _store[entry] = inner;
        }
        inner[element] = value;
        MutationCount++;
    }

    public void DeleteValue(string entry, string element)
    {
        Log.Add($"Delete:{entry}:{element}");
        if (_store.TryGetValue(entry, out var inner))
            inner.Remove(element);
        MutationCount++;
    }
}
