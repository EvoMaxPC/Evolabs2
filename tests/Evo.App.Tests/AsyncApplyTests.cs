using Evo.Core.Actions;
using Evo.Core.Confirmation;
using Evo.Core.Enums;
using Evo.Core.Models;
using Evo.Core.Restore;
using Evo.Core.System;
using Evo.Catalog.Model;
using Evo.Detection;
using Evo.Detection.Model;
using Evo.Testing;
using Microsoft.Win32;
using Xunit;
using System.Threading;
using System.Threading.Tasks;
using System.Collections.Generic;
using System.Linq;

namespace Evo.App.Tests;

public class AsyncApplyTests
{
    private const int TestBuild = 26100;

    private static FakeSystemEnvironment ClientEnv() => FakeSystemEnvironment.Win11_24H2_Client();

    private static CompatibilityResult SupportedResult(int build = TestBuild) => new()
    {
        Status = CompatibilityStatus.Supported,
        Build = build,
        Ubr = 3915,
        EditionId = "Professional",
        InstallationType = "Client",
        Architecture = "x64",
    };

    private static CapabilityDefinition SafeCapability(string id, int sectionId = 1, IReadOnlyList<int>? supportedBuilds = null) => new()
    {
        Id = id,
        Name = $"Capacidad {id}",
        Description = $"Descripción de {id}",
        SectionId = sectionId,
        Risk = RiskLevel.Safe,
        SecurityImpact = Evo.Core.Enums.SecurityImpact.Neutral,
        Privilege = PrivilegeLevel.User,
        Restore = RestoreLevel.SessionUndo,
        Reversibility = Evo.Core.Enums.Reversibility.Reversible,
        Confirmation = ConfirmationType.None,
        State = CapabilityState.Implemented,
        SupportedBuilds = supportedBuilds ?? [TestBuild],
        Actions =
        [
            new RegistryAction
            {
                Order = 1,
                Description = $"Set {id}",
                Hive = RegistryHiveKind.CurrentUser,
                KeyPath = @"Software\Evo\Test",
                ValueName = id,
                Operation = RegistryOperation.Set,
                ValueType = RegistryValueType.DWord,
                Value = "1",
            },
        ],
    };

    private static CapabilityDefinition RestorePointCapability(string id, int sectionId = 13) => SafeCapability(id, sectionId) with
    {
        Risk = RiskLevel.High,
        Restore = RestoreLevel.RestorePoint,
        Confirmation = ConfirmationType.SummaryAndRestorePoint,
    };

    private static MainViewModel CreateVm(IReadOnlyList<CapabilityDefinition> capabilities, IRestorePointService restorePoints, IRegistryAccessor? registry = null)
    {
        return MainViewModel.CreateForTest(
            ClientEnv(),
            SupportedResult(),
            capabilities,
            new FakeConfirmationProvider { Approve = true },
            restorePoints,
            new FakeCommandRunner(),
            registry ?? new FakeRegistryAccessor());
    }

    private sealed class WaitingRestoreService : IRestorePointService
    {
        private readonly TaskCompletionSource<bool> _tcs;
        public WaitingRestoreService(TaskCompletionSource<bool> tcs) => _tcs = tcs;
        public List<string> Calls { get; } = [];
        public Task<bool> IsAvailableAsync(CancellationToken cancellationToken = default)
        {
            Calls.Add("available");
            return _tcs.Task;
        }
        public Task<RestorePointResult> CreateAsync(string description, CancellationToken cancellationToken = default)
        {
            Calls.Add($"create:{description}");
            return Task.FromResult(RestorePointResult.Ok("rp-1"));
        }
    }

    [Fact]
    public async Task ApplyAsync_DevuelveElControlAntesDeQueTermineElPuntoDeRestauracion()
    {
        var tcs = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        var restore = new WaitingRestoreService(tcs);
        var caps = new List<CapabilityDefinition> { RestorePointCapability("cap.wait") };
        var vm = CreateVm(caps, restore);
        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "cap.wait"));

        var task = vm.ApplyAsync(cap);

        Assert.False(task.IsCompleted);

        tcs.SetResult(true);

        await task;

        Assert.True(task.IsCompleted);
        Assert.True(vm.HasResults);
    }

    [Fact]
    public async Task ApplyAsync_SinProteccionDelSistema_RechazaSinMutar()
    {
        var registry = new FakeRegistryAccessor();
        var restore = new FakeRestorePointService { Available = false };
        var caps = new List<CapabilityDefinition> { RestorePointCapability("cap.norp") };
        var vm = CreateVm(caps, restore, registry);
        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "cap.norp"));

        var result = await vm.ApplyAsync(cap);

        Assert.Contains("Requiere punto de restauración y la Protección del sistema no está disponible (cap.norp).", result.ResultsText);
        Assert.Equal(0, registry.MutationCount);
        Assert.Null(registry.GetValue(RegistryHive.CurrentUser, @"Software\Evo\Test", "cap.norp"));
    }

    [Fact]
    public async Task ApplyAsync_ConTokenCancelado_NoLanzaExcepcion()
    {
        var cts = new CancellationTokenSource();
        cts.Cancel();
        var caps = new List<CapabilityDefinition> { SafeCapability("cap.cancel") };
        var vm = CreateVm(caps, new FakeRestorePointService { Available = true });
        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "cap.cancel"));

        var exception = await Record.ExceptionAsync(() => vm.ApplyAsync(cap, cts.Token));

        Assert.Null(exception);
    }

    [Fact]
    public async Task IsBusy_EsVerdaderoDuranteLaOperacionYFalsoAlTerminar()
    {
        var tcs = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        var restore = new WaitingRestoreService(tcs);
        var caps = new List<CapabilityDefinition> { RestorePointCapability("cap.busy") };
        var vm = CreateVm(caps, restore);
        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "cap.busy"));

        Assert.False(vm.IsBusy);

        var task = vm.ApplyAsync(cap);

        Assert.True(vm.IsBusy);

        tcs.SetResult(true);
        await task;

        Assert.False(vm.IsBusy);
    }

    [Fact]
    public async Task ApplyAsync_RechazaUnaSegundaOperacionMientrasHayUnaEnCurso()
    {
        var tcs = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        var restore = new WaitingRestoreService(tcs);
        var caps = new List<CapabilityDefinition>
        {
            RestorePointCapability("cap.first"),
            SafeCapability("cap.second")
        };
        var vm = CreateVm(caps, restore);
        var cap1 = vm.Sections.SelectMany(s => s.Capabilities).Single(c => c.Id == "cap.first");
        var cap2 = vm.Sections.SelectMany(s => s.Capabilities).Single(c => c.Id == "cap.second");

        var task1 = vm.ApplyAsync(cap1);
        Assert.True(vm.IsBusy);

        var result2 = await vm.ApplyAsync(cap2);

        Assert.Contains("Hay otra operación en curso; esperá a que termine.", result2.ResultsText);

        tcs.SetResult(true);
        await task1;

        Assert.False(vm.IsBusy);
    }
}
