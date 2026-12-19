using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using Evo.Core.System;

namespace Evo.Windows;

public sealed record BcdProcessResult(int ExitCode, string Output);

public sealed class WindowsBcdAccessor : IBcdAccessor
{
    private const int MaximumOutputCharacters = 32 * 1024;
    private readonly Func<IReadOnlyList<string>, BcdProcessResult>? _runner;

    public WindowsBcdAccessor(Func<IReadOnlyList<string>, BcdProcessResult>? runner = null)
    {
        _runner = runner;
    }

    public string? GetValue(string entry, string element)
    {
        if (!BcdPolicy.IsEntryAllowed(entry))
            throw new ArgumentException($"La entrada BCD '{entry}' no está permitida.", nameof(entry));
        if (!BcdPolicy.IsElementAllowed(entry, element))
            throw new ArgumentException($"El elemento BCD '{element}' no está permitido para la entrada '{entry}'.", nameof(element));

        var result = RunBcd(["/enum", entry]);
        if (result.ExitCode != 0)
            throw new InvalidOperationException($"bcdedit falló con código {result.ExitCode}: {result.Output}");

        var pattern = $@"^\s*{Regex.Escape(element)}\s+(\S+)\s*$";
        var regex = new Regex(pattern, RegexOptions.IgnoreCase);
        foreach (var line in result.Output.Split(['\r', '\n'], StringSplitOptions.RemoveEmptyEntries))
        {
            var match = regex.Match(line);
            if (match.Success)
                return match.Groups[1].Value;
        }

        return null;
    }

    public void SetValue(string entry, string element, string value)
    {
        if (!BcdPolicy.IsEntryAllowed(entry))
            throw new ArgumentException($"La entrada BCD '{entry}' no está permitida.", nameof(entry));
        if (!BcdPolicy.IsElementAllowed(entry, element))
            throw new ArgumentException($"El elemento BCD '{element}' no está permitido para la entrada '{entry}'.", nameof(element));
        if (!BcdPolicy.IsValueAllowed(entry, element, value))
            throw new ArgumentException($"El valor BCD '{value}' para el elemento '{element}' no está permitido.", nameof(value));

        var result = RunBcd(["/set", entry, element, value]);
        if (result.ExitCode != 0)
            throw new InvalidOperationException($"bcdedit falló con código {result.ExitCode}: {result.Output}");
    }

    public void DeleteValue(string entry, string element)
    {
        if (!BcdPolicy.IsEntryAllowed(entry))
            throw new ArgumentException($"La entrada BCD '{entry}' no está permitida.", nameof(entry));
        if (!BcdPolicy.IsElementAllowed(entry, element))
            throw new ArgumentException($"El elemento BCD '{element}' no está permitido para la entrada '{entry}'.", nameof(element));

        var result = RunBcd(["/deletevalue", entry, element]);
        if (result.ExitCode != 0)
            throw new InvalidOperationException($"bcdedit falló con código {result.ExitCode}: {result.Output}");
    }

    private BcdProcessResult RunBcd(IReadOnlyList<string> arguments)
    {
        if (_runner is not null)
            return _runner(arguments);

        var executable = ResolveSystemExecutable("bcdedit.exe");
        if (executable is null)
            throw new InvalidOperationException("No se pudo resolver bcdedit.exe en System32.");

        var start = new ProcessStartInfo
        {
            FileName = executable,
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            WorkingDirectory = Environment.GetFolderPath(Environment.SpecialFolder.System),
        };
        foreach (var arg in arguments)
            start.ArgumentList.Add(arg);

        using var process = new Process { StartInfo = start, EnableRaisingEvents = true };
        if (!process.Start())
            throw new InvalidOperationException("No se pudo iniciar bcdedit.exe.");

        var outputTask = Task.Run(() =>
        {
            var stdout = process.StandardOutput.ReadToEnd();
            var stderr = process.StandardError.ReadToEnd();
            return stdout + Environment.NewLine + stderr;
        });

        var exited = process.WaitForExit(30_000);
        if (!exited)
        {
            try { process.Kill(entireProcessTree: true); } catch { }
            process.WaitForExit();
            throw new TimeoutException("bcdedit excedió el tiempo máximo de 30 segundos.");
        }

        var output = outputTask.Result;
        // Limitar salida a 32KB
        if (output.Length > MaximumOutputCharacters)
            output = output.Substring(0, MaximumOutputCharacters);

        return new BcdProcessResult(process.ExitCode, output);
    }

    private static string? ResolveSystemExecutable(string fileName)
    {
        if (Path.GetFileName(fileName) != fileName || fileName.Contains(':') || fileName.Contains('/') || fileName.Contains('\\'))
            return null;

        var directory = Environment.GetFolderPath(Environment.SpecialFolder.System);
        if (Environment.Is64BitOperatingSystem && !Environment.Is64BitProcess)
            directory = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), "Sysnative");
        var path = Path.GetFullPath(Path.Combine(directory, fileName));
        return string.Equals(Path.GetDirectoryName(path), Path.GetFullPath(directory), StringComparison.OrdinalIgnoreCase)
            ? path
            : null;
    }
}
