using System.Globalization;
using Evo.Core.Restore;
using Evo.Core.System;
using Microsoft.Win32;

namespace Evo.Windows;

/// <summary>Servicio real de puntos de restauración con WMI.</summary>
public sealed class WindowsRestorePointService : IRestorePointService
{
    private readonly ISystemRestoreBackend _backend;
    private readonly IRegistryAccessor _registry;
    private readonly TimeSpan _createTimeout;

    private const string PolicyPath = @"SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore";
    private const string PolicyValue = "DisableSR";
    private const string FrequencyPath = @"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SystemRestore";
    private const string FrequencyValue = "SystemRestorePointCreationFrequency";

    public WindowsRestorePointService(ISystemRestoreBackend backend, IRegistryAccessor registry, TimeSpan? createTimeout = null)
    {
        _backend = backend;
        _registry = registry;
        _createTimeout = createTimeout ?? TimeSpan.FromMinutes(5);
    }

    public WindowsRestorePointService()
        : this(new SystemManagementRestoreBackend(), new WindowsRegistryAccessor())
    {
    }

    public async Task<bool> IsAvailableAsync(CancellationToken cancellationToken = default)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            object? disableSr = await Task.Run(() => _registry.GetValue(RegistryHive.LocalMachine, PolicyPath, PolicyValue), cancellationToken).ConfigureAwait(false);
            if (disableSr is not null)
            {
                try
                {
                    long v = Convert.ToInt64(disableSr, CultureInfo.InvariantCulture);
                    if (v == 1)
                    {
                        return false;
                    }
                }
                catch
                {
                    // Si no se puede convertir, ignorar y seguir.
                }
            }

            bool reachable = await Task.Run(() => _backend.IsReachable(), cancellationToken).ConfigureAwait(false);
            return reachable;
        }
        catch (OperationCanceledException)
        {
            throw;
        }
        catch
        {
            return false;
        }
    }

    public async Task<RestorePointResult> CreateAsync(string description, CancellationToken cancellationToken = default)
    {
        cancellationToken.ThrowIfCancellationRequested();

        string desc = description.Length > 256 ? description.Substring(0, 256) : description;

        if (!await IsAvailableAsync(cancellationToken).ConfigureAwait(false))
        {
            return RestorePointResult.Fail("La Protección del sistema no está disponible: no se puede crear el punto de restauración.");
        }

        uint maxBefore = 0;
        try
        {
            var before = await Task.Run(() => _backend.ListRestorePoints(), cancellationToken).ConfigureAwait(false);
            if (before.Count > 0)
            {
                maxBefore = before.Max(p => p.SequenceNumber);
            }
        }
        catch (OperationCanceledException)
        {
            throw;
        }
        catch
        {
            // Si no se puede listar, asumir 0.
        }

        object? priorValue = null;
        RegistryValueKind priorKind = RegistryValueKind.Unknown;
        bool hadPrior = false;
        try
        {
            priorValue = await Task.Run(() => _registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue), cancellationToken).ConfigureAwait(false);
            if (_registry is IRegistryKindReader kindReader)
            {
                priorKind = await Task.Run(() => kindReader.GetKind(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue), cancellationToken).ConfigureAwait(false);
                hadPrior = priorKind != RegistryValueKind.Unknown;
                if (!hadPrior && priorValue is not null)
                {
                    hadPrior = true;
                    priorKind = RegistryValueKind.DWord;
                }
            }
            else
            {
                hadPrior = priorValue is not null;
                priorKind = RegistryValueKind.DWord;
            }
        }
        catch (OperationCanceledException)
        {
            throw;
        }
        catch
        {
            hadPrior = false;
        }

        bool frequencyWriteFailed = false;
        string frequencyWriteError = string.Empty;

        try
        {
            try
            {
                await Task.Run(() => _registry.SetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue, 0, RegistryValueKind.DWord), cancellationToken).ConfigureAwait(false);
            }
            catch (OperationCanceledException)
            {
                throw;
            }
            catch (Exception ex)
            {
                frequencyWriteFailed = true;
                frequencyWriteError = ex.Message;
            }

            uint code;
            try
            {
                using var timeoutCts = new CancellationTokenSource(_createTimeout);
                using var linkedCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken, timeoutCts.Token);
                var createTask = Task.Run(() => _backend.CreateRestorePoint(desc, 12, 100), linkedCts.Token);
                var delayTask = Task.Delay(_createTimeout, cancellationToken);
                var completed = await Task.WhenAny(createTask, delayTask).ConfigureAwait(false);
                if (completed == delayTask)
                {
                    cancellationToken.ThrowIfCancellationRequested();
                    if (timeoutCts.IsCancellationRequested)
                    {
                        return RestorePointResult.Fail("La creación del punto de restauración excedió el tiempo límite de 5 minutos.");
                    }
                }

                code = await createTask.ConfigureAwait(false);
            }
            catch (OperationCanceledException)
            {
                throw;
            }
            catch (Exception ex)
            {
                string msg = $"Error al crear el punto de restauración: {ex.Message}";
                if (frequencyWriteFailed)
                {
                    msg += $" (no se pudo ajustar SystemRestorePointCreationFrequency: {frequencyWriteError})";
                }

                return RestorePointResult.Fail(msg);
            }

            if (code != 0)
            {
                return RestorePointResult.Fail($"La creación del punto de restauración falló con código {code}.");
            }

            IReadOnlyList<RestorePointInfo> after;
            try
            {
                after = await Task.Run(() => _backend.ListRestorePoints(), cancellationToken).ConfigureAwait(false);
            }
            catch (OperationCanceledException)
            {
                throw;
            }
            catch (Exception ex)
            {
                return RestorePointResult.Fail($"No se pudo verificar el punto de restauración: {ex.Message}");
            }

            RestorePointInfo? found = null;
            foreach (var p in after)
            {
                if (p.SequenceNumber > maxBefore && string.Equals(p.Description, desc, StringComparison.Ordinal))
                {
                    if (found is null || p.SequenceNumber > found.SequenceNumber)
                    {
                        found = p;
                    }
                }
            }

            if (found is null)
            {
                string baseMsg = "Windows no creó el punto de restauración (posible límite de frecuencia o Protección del sistema apagada)";
                if (frequencyWriteFailed)
                {
                    baseMsg = $"No se pudo ajustar SystemRestorePointCreationFrequency ({frequencyWriteError}): {baseMsg}";
                }

                return RestorePointResult.Fail(baseMsg);
            }

            return RestorePointResult.Ok(found.SequenceNumber.ToString(CultureInfo.InvariantCulture));
        }
        finally
        {
            try
            {
                if (hadPrior)
                {
                    await Task.Run(() => _registry.SetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue, priorValue!, priorKind), CancellationToken.None).ConfigureAwait(false);
                }
                else
                {
                    await Task.Run(() => _registry.DeleteValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue), CancellationToken.None).ConfigureAwait(false);
                }
            }
            catch
            {
            }
        }
    }
}
