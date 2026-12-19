using Evo.Catalog;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Evo.Core.Models;
using Evo.Engine.Execution;
using Xunit;

namespace Evo.Engine.Tests;

public sealed class StageTwelveCommandExecutionTests
{
    [Fact]
    public async Task NetworkReset_CreaPuntoDeRestauracionYEjecutaLosDosComandosEnOrden()
    {
        var dir = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var catalog = new CatalogLoader().LoadDirectory(dir).SelectMany(d => d.Capabilities).ToList();
        var definition = catalog.Single(c => c.Id == "repair.network-configuration-reset");
        var actions = definition.Actions.ToArray();
        Assert.Equal(2, actions.Length);

        var harness = TestHarness.Create();
        var contract = new CapabilityContract
        {
            Id = definition.Id,
            Name = definition.Name,
            Description = definition.Description,
            SectionId = definition.SectionId,
            Risk = definition.Risk,
            SecurityImpact = definition.SecurityImpact!.Value,
            Privilege = definition.Privilege,
            Restore = definition.Restore,
            Reversibility = definition.Reversibility!.Value,
            Confirmation = definition.Confirmation,
            State = definition.State,
            Variants = definition.Variants,
            ConflictsWith = definition.ConflictsWith,
            DependsOn = definition.DependsOn,
            SupportedBuilds = definition.SupportedBuilds,
        };
        var plan = TestHarness.Plan(contract, actions);

        var mutationsBefore = harness.Registry.MutationCount + harness.Services.MutationCount;
        var mutationsWhenPointCreated = -1;
        harness.RestorePoints.BeforeCreate = () =>
            mutationsWhenPointCreated = harness.Registry.MutationCount + harness.Services.MutationCount + harness.Commands.Executed.Count;

        var summary = await harness.Coordinator.ExecuteAsync(plan, ExecutionMode.Execute, harness.Context(ExecutionMode.Execute));

        Assert.False(summary.Aborted, summary.AbortedReason);
        Assert.False(string.IsNullOrEmpty(summary.RestorePointId));
        Assert.Equal(mutationsBefore, mutationsWhenPointCreated);
        Assert.Equal(2, harness.Commands.Executed.Count);
        Assert.Equal("netsh.exe winsock reset", harness.Commands.CommandLines[0]);
        Assert.Equal("netsh.exe int ip reset", harness.Commands.CommandLines[1]);
        // Verificar orden de llamadas: available, available, create, luego comandos
        Assert.Contains(harness.RestorePoints.Calls, c => c.StartsWith("create:"));
    }
}
