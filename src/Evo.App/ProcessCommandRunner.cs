using System.Diagnostics;
using System.IO;
using Evo.Core.Actions;
using Evo.Core.System;

namespace Evo.App;

/// <summary>Ejecutor Windows de comandos cerrados por la allowlist compilada.</summary>
public sealed class ProcessCommandRunner : ICommandRunner
{
    private const int MaximumOutputCharacters = 32 * 1024;
    private readonly CommandAllowlist _allowlist;

    public ProcessCommandRunner(CommandAllowlist? allowlist = null)
    {
        _allowlist = allowlist ?? CommandAllowlist.Default;
    }

    public async Task<CommandResult> RunCommandAsync(
        string fileName,
        IReadOnlyList<string> arguments,
        CancellationToken cancellationToken = default)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(fileName);
        ArgumentNullException.ThrowIfNull(arguments);
        cancellationToken.ThrowIfCancellationRequested();

        if (!_allowlist.IsAllowed(fileName, arguments))
            return Failed("El par ejecutable/argumentos no está permitido.");
        if (!OperatingSystem.IsWindows())
            return Failed("La ejecución de comandos solo está disponible en Windows.");

        var executable = ResolveSystemExecutable(fileName);
        if (executable is null)
            return Failed("El ejecutable solicitado no pertenece a System32.");

        var start = new ProcessStartInfo
        {
            FileName = executable,
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            WorkingDirectory = Environment.GetFolderPath(Environment.SpecialFolder.System),
        };
        foreach (var argument in arguments)
            start.ArgumentList.Add(argument);

        using var process = new Process { StartInfo = start, EnableRaisingEvents = true };
        try
        {
            if (!process.Start())
                return Failed("No se pudo iniciar el proceso.");
        }
        catch (Exception exception) when (exception is System.ComponentModel.Win32Exception or InvalidOperationException)
        {
            return Failed($"No se pudo iniciar el proceso: {exception.Message}");
        }

        using var registration = cancellationToken.Register(static state =>
        {
            try
            {
                var running = (Process)state!;
                if (!running.HasExited)
                    running.Kill(entireProcessTree: true);
            }
            catch (InvalidOperationException) { }
            catch (System.ComponentModel.Win32Exception) { }
        }, process);

        var stdoutTask = ReadLimitedAsync(process.StandardOutput.BaseStream, MaximumOutputCharacters);
        var stderrTask = ReadLimitedAsync(process.StandardError.BaseStream, MaximumOutputCharacters);
        try
        {
            await process.WaitForExitAsync(cancellationToken).ConfigureAwait(false);
            cancellationToken.ThrowIfCancellationRequested();
            return new CommandResult
            {
                ExitCode = process.ExitCode,
                StandardOutput = (await stdoutTask.ConfigureAwait(false)).Text,
                StandardError = (await stderrTask.ConfigureAwait(false)).Text,
            };
        }
        catch (OperationCanceledException)
        {
            TryKill(process);
            try { await process.WaitForExitAsync(CancellationToken.None).ConfigureAwait(false); }
            catch (InvalidOperationException) { }
            throw;
        }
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

    private static async Task<(string Text, bool Truncated)> ReadLimitedAsync(Stream stream, int limit)
    {
        var byteLimit = checked(limit * 4 + 4);
        var buffer = new byte[4096];
        using var captured = new MemoryStream(Math.Min(byteLimit, 4096));
        var truncated = false;
        while (true)
        {
            var count = await stream.ReadAsync(buffer.AsMemory()).ConfigureAwait(false);
            if (count == 0)
                break;
            var keep = Math.Min(count, Math.Max(0, byteLimit - (int)captured.Length));
            if (keep > 0)
                captured.Write(buffer, 0, keep);
            if (keep < count)
                truncated = true;
        }

        var decoded = CommandOutputDecoder.Decode(captured.GetBuffer().AsSpan(0, (int)captured.Length));
        var limited = CommandOutputDecoder.Limit(decoded, limit);
        if (truncated && decoded.Length <= limit)
            limited += "\n[salida truncada]";
        return (limited, truncated || decoded.Length > limit);
    }

    private static void TryKill(Process process)
    {
        try
        {
            if (!process.HasExited)
                process.Kill(entireProcessTree: true);
        }
        catch (InvalidOperationException) { }
        catch (System.ComponentModel.Win32Exception) { }
    }

    private static CommandResult Failed(string message) => new()
    {
        ExitCode = -1,
        StandardError = message,
    };
}
