using System.Collections.Concurrent;
using Evo.Core.System;
using Evo.Testing;
using Evo.Windows;
using Microsoft.Win32;
using Xunit;

namespace Evo.Windows.Tests;

public sealed class WindowsRestorePointServiceTests
{
    private const string PolicyPath = @"SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore";
    private const string PolicyValue = "DisableSR";
    private const string FrequencyPath = @"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SystemRestore";
    private const string FrequencyValue = "SystemRestorePointCreationFrequency";

    private sealed class FakeSystemRestoreBackend : ISystemRestoreBackend
    {
        public bool IsReachableResult { get; set; } = true;
        public bool ThrowOnIsReachable { get; set; }
        public Exception? IsReachableException { get; set; }

        public uint CreateReturnCode { get; set; } = 0;
        public bool ThrowOnCreate { get; set; }
        public Exception? CreateException { get; set; }
        public bool AddPointOnCreate { get; set; } = true;
        public List<RestorePointInfo> Points { get; set; } = new();
        public string LastDescription { get; set; } = string.Empty;
        public uint LastType { get; set; }
        public uint LastEvent { get; set; }
        public int CreateCallCount { get; set; }
        public Action? OnCreate { get; set; }

        public bool IsReachable()
        {
            if (ThrowOnIsReachable)
            {
                throw IsReachableException ?? new InvalidOperationException("IsReachable failed");
            }

            return IsReachableResult;
        }

        public uint CreateRestorePoint(string description, uint restorePointType, uint eventType)
        {
            CreateCallCount++;
            LastDescription = description;
            LastType = restorePointType;
            LastEvent = eventType;
            OnCreate?.Invoke();
            if (ThrowOnCreate)
            {
                throw CreateException ?? new InvalidOperationException("Create failed");
            }

            if (CreateReturnCode == 0 && AddPointOnCreate)
            {
                uint max = Points.Count > 0 ? Points.Max(p => p.SequenceNumber) : 0;
                Points.Add(new RestorePointInfo(max + 1, description));
            }

            return CreateReturnCode;
        }

        public IReadOnlyList<RestorePointInfo> ListRestorePoints() => Points.ToList();
    }

    private sealed class SingleThreadSynchronizationContext : SynchronizationContext
    {
        private readonly BlockingCollection<(SendOrPostCallback Callback, object? State)> _queue = new();

        public override void Post(SendOrPostCallback d, object? state) => _queue.Add((d, state));

        public void Run()
        {
            foreach (var item in _queue.GetConsumingEnumerable())
            {
                item.Callback(item.State);
            }
        }

        public void Complete() => _queue.CompleteAdding();
    }

    [Fact]
    public async Task IsAvailable_FalseSiLaPoliticaDeshabilitaSystemRestore()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.LocalMachine, PolicyPath, PolicyValue, 1, RegistryValueKind.DWord);
        registry.ClearLog();
        var backend = new FakeSystemRestoreBackend { IsReachableResult = true };
        var service = new WindowsRestorePointService(backend, registry);

        bool result = await service.IsAvailableAsync().ConfigureAwait(false);

        Assert.False(result);
    }

    [Fact]
    public async Task IsAvailable_FalseSiElBackendNoEstaAlcanzable()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { IsReachableResult = false };
        var service = new WindowsRestorePointService(backend, registry);

        bool result = await service.IsAvailableAsync().ConfigureAwait(false);

        Assert.False(result);
    }

    [Fact]
    public async Task IsAvailable_TrueConPoliticaAusenteYBackendAlcanzable()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { IsReachableResult = true };
        var service = new WindowsRestorePointService(backend, registry);

        bool result = await service.IsAvailableAsync().ConfigureAwait(false);

        Assert.True(result);
    }

    [Fact]
    public async Task IsAvailable_FalseSiElBackendLanza()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { ThrowOnIsReachable = true, IsReachableException = new InvalidOperationException("boom") };
        var service = new WindowsRestorePointService(backend, registry);

        bool result = await service.IsAvailableAsync().ConfigureAwait(false);

        Assert.False(result);
    }

    [Fact]
    public async Task Create_ExitoCuandoApareceUnPuntoNuevoConSuDescripcion()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend();
        backend.Points.Add(new RestorePointInfo(1, "old"));
        var service = new WindowsRestorePointService(backend, registry, TimeSpan.FromSeconds(5));

        var result = await service.CreateAsync("EVO CLEAN — test.ok", CancellationToken.None).ConfigureAwait(false);

        Assert.True(result.Success);
        Assert.Equal("2", result.Id);
        Assert.Equal(12u, backend.LastType);
        Assert.Equal(100u, backend.LastEvent);
    }

    [Fact]
    public async Task Create_FallaSiElBackendDevuelveCodigoDistintoDeCero()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { CreateReturnCode = 5, AddPointOnCreate = false };
        var service = new WindowsRestorePointService(backend, registry);

        var result = await service.CreateAsync("desc", CancellationToken.None).ConfigureAwait(false);

        Assert.False(result.Success);
        Assert.Contains("5", result.ErrorMessage);
    }

    [Fact]
    public async Task Create_FallaSiElPuntoNoApareceTrasLaLlamada()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { AddPointOnCreate = false };
        backend.Points.Add(new RestorePointInfo(1, "old"));
        var service = new WindowsRestorePointService(backend, registry);

        var result = await service.CreateAsync("new-desc", CancellationToken.None).ConfigureAwait(false);

        Assert.False(result.Success);
        Assert.Contains("Windows no creó el punto", result.ErrorMessage);
    }

    [Fact]
    public async Task Create_PoneLaFrecuenciaACeroYRestauraElValorAnterior()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue, 1440, RegistryValueKind.DWord);
        registry.ClearLog();
        var backend = new FakeSystemRestoreBackend();
        backend.Points.Add(new RestorePointInfo(10, "prev"));
        string? valueDuringCreate = null;
        backend.OnCreate = () =>
        {
            valueDuringCreate = registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue)?.ToString();
        };

        var service = new WindowsRestorePointService(backend, registry);

        var result = await service.CreateAsync("desc", CancellationToken.None).ConfigureAwait(false);

        Assert.True(result.Success);
        Assert.Equal("0", valueDuringCreate);
        object? after = registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue);
        Assert.Equal(1440, Convert.ToInt32(after));
    }

    [Fact]
    public async Task Create_BorraLaFrecuenciaSiNoExistiaAntes()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend();
        var service = new WindowsRestorePointService(backend, registry);

        var result = await service.CreateAsync("desc", CancellationToken.None).ConfigureAwait(false);

        Assert.True(result.Success);
        object? after = registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue);
        Assert.Null(after);
    }

    [Fact]
    public async Task Create_RestauraLaFrecuenciaAunqueElBackendLance()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue, 1440, RegistryValueKind.DWord);
        registry.ClearLog();
        var backend = new FakeSystemRestoreBackend { ThrowOnCreate = true, CreateException = new InvalidOperationException("fail create") };
        var service = new WindowsRestorePointService(backend, registry);

        var result = await service.CreateAsync("desc", CancellationToken.None).ConfigureAwait(false);

        Assert.False(result.Success);
        object? after = registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue);
        Assert.Equal(1440, Convert.ToInt32(after));
    }

    [Fact]
    public async Task Create_NoHaceNadaSiLaCancelacionYaEstabaPedida()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue, 1440, RegistryValueKind.DWord);
        registry.ClearLog();
        var backend = new FakeSystemRestoreBackend();
        var service = new WindowsRestorePointService(backend, registry);
        using var cts = new CancellationTokenSource();
        cts.Cancel();

        await Assert.ThrowsAsync<OperationCanceledException>(async () => await service.CreateAsync("desc", cts.Token).ConfigureAwait(false));

        Assert.Equal(0, backend.CreateCallCount);
        object? after = registry.GetValue(RegistryHive.LocalMachine, FrequencyPath, FrequencyValue);
        Assert.Equal(1440, Convert.ToInt32(after));
    }

    [Fact]
    public async Task Create_TruncaLaDescripcionA256()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend();
        var service = new WindowsRestorePointService(backend, registry);
        string longDesc = new string('a', 300);

        var result = await service.CreateAsync(longDesc, CancellationToken.None).ConfigureAwait(false);

        Assert.True(result.Success);
        Assert.Equal(256, backend.LastDescription.Length);
        Assert.Equal(longDesc.Substring(0, 256), backend.LastDescription);
    }

    [Fact]
    public void NoHayInterbloqueoConContextoDeSincronizacionDeUnHilo()
    {
        var registry = new FakeRegistryAccessor();
        var backend = new FakeSystemRestoreBackend { IsReachableResult = true };
        var service = new WindowsRestorePointService(backend, registry, TimeSpan.FromSeconds(2));

        var context = new SingleThreadSynchronizationContext();
        SynchronizationContext.SetSynchronizationContext(context);
        var pumpThread = new Thread(context.Run) { IsBackground = true };
        pumpThread.Start();

        var tcs = new TaskCompletionSource<bool>();
        context.Post(_ =>
        {
            try
            {
                bool r = service.IsAvailableAsync().GetAwaiter().GetResult();
                tcs.SetResult(r);
            }
            catch (Exception ex)
            {
                tcs.SetException(ex);
            }
        }, null);

        bool completed = tcs.Task.Wait(TimeSpan.FromSeconds(10));
        Assert.True(completed, "IsAvailableAsync se interbloqueó con SynchronizationContext de un hilo");
        Assert.True(tcs.Task.Result);

        context.Complete();
        pumpThread.Join(TimeSpan.FromSeconds(2));
        SynchronizationContext.SetSynchronizationContext(null);
    }

    [Fact]
    public async Task ServicioReal_IsAvailable_NoLanzaEnEsteEquipo()
    {
        var service = new WindowsRestorePointService();
        bool result = false;
        Exception? ex = null;
        try
        {
            result = await service.IsAvailableAsync().ConfigureAwait(false);
        }
        catch (Exception e)
        {
            ex = e;
        }

        Assert.Null(ex);
        Assert.True(result == true || result == false);
    }
}
