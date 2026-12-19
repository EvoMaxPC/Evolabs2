using System.Text;

namespace Evo.Core.System;

/// <summary>Decodificador determinista de salida de procesos, incluyendo BOM habitual.</summary>
public static class CommandOutputDecoder
{
    private static readonly UTF8Encoding Utf8 = new(false, false);

    /// <summary>Decodifica UTF-8 (predeterminado), UTF-8 BOM, UTF-16 LE y UTF-16 BE.</summary>
    public static string Decode(ReadOnlySpan<byte> bytes)
    {
        if (bytes.Length >= 3 && bytes[0] == 0xEF && bytes[1] == 0xBB && bytes[2] == 0xBF)
            return Utf8.GetString(bytes[3..]);
        if (bytes.Length >= 2 && bytes[0] == 0xFF && bytes[1] == 0xFE)
            return Encoding.Unicode.GetString(bytes[2..]);
        if (bytes.Length >= 2 && bytes[0] == 0xFE && bytes[1] == 0xFF)
            return Encoding.BigEndianUnicode.GetString(bytes[2..]);
        return Utf8.GetString(bytes);
    }

    /// <summary>Trunca por caracteres, indicando que la salida quedó limitada.</summary>
    public static string Limit(string text, int maximumCharacters)
    {
        ArgumentNullException.ThrowIfNull(text);
        ArgumentOutOfRangeException.ThrowIfNegative(maximumCharacters);
        if (text.Length <= maximumCharacters)
            return text;
        return text[..maximumCharacters] + "\n[salida truncada]";
    }
}
