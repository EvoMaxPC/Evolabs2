using System.Text.Json;
using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Xunit;

namespace Evo.Catalog.Tests;

public sealed class StageTenCommandCatalogTests
{
    private static CatalogDocument ReadSection14() =>
        new CatalogLoader().LoadFile(Path.Combine(AppContext.BaseDirectory, "capabilities", "section14_repair_diagnostic.json"));

    [Fact]
    public void SectionFourteenValidatesAgainstCompiledCommandAllowlist()
    {
        // Validar el catalogo completo (cross-section conflicts), no solo seccion14,
        // porque repair.ntp-fix declara conflicto con system.time.ntp-servers (seccion9).
        var catalogDirectory = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var docs = new CatalogLoader().LoadDirectory(catalogDirectory);
        var catalog = new CapabilityCatalog(docs[0].Metadata, docs.SelectMany(d => d.Capabilities));
        var report = new CatalogValidator().Validate(catalog);
        Assert.True(report.IsValid, report.ErrorSummary);
    }

    [Fact]
    public void DefaultAllowlistEqualsImplementedCatalogCommands()
    {
        var catalogDirectory = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var implementedCommands = new CatalogLoader()
            .LoadDirectory(catalogDirectory)
            .SelectMany(document => document.Capabilities)
            .Where(capability => capability.State == CapabilityState.Implemented)
            .SelectMany(capability => capability.Actions.OfType<CommandAction>())
            .Select(action => Pair(action.FileName, action.Arguments))
            .ToHashSet(StringComparer.Ordinal);
        var allowlistCommands = CommandAllowlist.Default.Commands
            .Select(command => Pair(command.FileName, command.Arguments))
            .ToHashSet(StringComparer.Ordinal);

        var extras = allowlistCommands.Except(implementedCommands, StringComparer.Ordinal)
            .OrderBy(pair => pair, StringComparer.Ordinal).ToArray();
        var missing = implementedCommands.Except(allowlistCommands, StringComparer.Ordinal)
            .OrderBy(pair => pair, StringComparer.Ordinal).ToArray();
        Assert.True(extras.Length == 0 && missing.Length == 0,
            $"La allowlist y el catálogo Implemented difieren. Sobran: [{string.Join(", ", extras)}]. " +
            $"Faltan: [{string.Join(", ", missing)}].");
    }

    private static string Pair(string fileName, IReadOnlyList<string> arguments) =>
        JsonSerializer.Serialize(new { fileName = fileName.ToLowerInvariant(), arguments });

    [Theory]
    [InlineData("repair.disk-check", "chkdsk.exe", "/scan /perf", "0,1,2", CapabilityState.Implemented, RiskLevel.Safe, ConfirmationType.None)]
    [InlineData("repair.sfc-scan", "sfc.exe", "/scannow", "0", CapabilityState.Implemented, RiskLevel.High, ConfirmationType.SummaryAndRestorePoint)]
    [InlineData("repair.dism-restore-health", "dism.exe", "/online /cleanup-image /restorehealth", "0,3010", CapabilityState.Implemented, RiskLevel.High, ConfirmationType.SummaryAndRestorePoint)]
    public void TargetCapabilityKeepsMetadataAndHasExpectedCommand(
        string id, string fileName, string argumentText, string successExitCodes,
        CapabilityState state, RiskLevel risk, ConfirmationType confirmation)
    {
        var capability = ReadSection14().Capabilities.Single(item => item.Id == id);
        var action = Assert.IsType<CommandAction>(Assert.Single(capability.Actions));
        Assert.Equal(state, capability.State);
        Assert.Equal(risk, capability.Risk);
        Assert.Equal(confirmation, capability.Confirmation);
        Assert.Equal(fileName, action.FileName);
        Assert.Equal(argumentText.Split(' '), action.Arguments);
        Assert.Equal(successExitCodes.Split(',').Select(value => int.Parse(value)), action.AllowedExitCodes);
        Assert.False(action.IgnoreExitCode);
        Assert.Equal(3600, action.TimeoutSeconds);
    }

    [Theory]
    [InlineData("repair.disk-check", "dism.exe", "/online", "/cleanup-image", "/scanhealth")]
    [InlineData("repair.sfc-scan", "cmd.exe", "/c", "whoami", "")]
    [InlineData("repair.dism-restore-health", "dism.exe", "/online", "/cleanup-image", "/scanhealth")]
    public void ImplementedCommandOutsideAllowlistIsRejected(
        string id, string fileName, string arg1, string arg2, string arg3)
    {
        var document = ReadSection14();
        var changed = document.Capabilities.Select(capability => capability.Id != id
            ? capability
            : capability with
            {
                Actions = [Assert.IsType<CommandAction>(capability.Actions[0]) with
                {
                    FileName = fileName,
                    Arguments = new[] { arg1, arg2, arg3 }.Where(value => value.Length > 0).ToArray(),
                }],
            }).ToArray();
        var report = new CatalogValidator().Validate(new CapabilityCatalog(document.Metadata, changed));
        Assert.Contains(report.Errors, issue => issue.Rule == "R-COMMAND-ALLOWLIST" && issue.CapabilityId == id);
    }

    [Fact]
    public void ImplementedCommandWithOutOfRangeTimeoutIsRejected()
    {
        var document = ReadSection14();
        var changed = document.Capabilities.Select(capability => capability.Id != "repair.sfc-scan"
            ? capability
            : capability with
            {
                Actions = [Assert.IsType<CommandAction>(capability.Actions[0]) with { TimeoutSeconds = 3601 }],
            }).ToArray();
        var report = new CatalogValidator().Validate(new CapabilityCatalog(document.Metadata, changed));
        Assert.Contains(report.Errors, issue => issue.Rule == "R-ACTION" && issue.CapabilityId == "repair.sfc-scan");
    }

    [Fact]
    public void ImplementedCommandWithEmptyExitCodeListIsRejected()
    {
        var document = ReadSection14();
        var changed = document.Capabilities.Select(capability => capability.Id != "repair.sfc-scan"
            ? capability
            : capability with
            {
                Actions = [Assert.IsType<CommandAction>(capability.Actions[0]) with { AllowedExitCodes = [] }],
            }).ToArray();
        var report = new CatalogValidator().Validate(new CapabilityCatalog(document.Metadata, changed));
        Assert.Contains(report.Errors, issue => issue.Rule == "R-ACTION" && issue.CapabilityId == "repair.sfc-scan");
    }

    [Fact]
    public void SectionFourteenContainsOnlyThreeNewImplementedCapabilities()
    {
        var implemented = ReadSection14().Capabilities.Where(item => item.State == CapabilityState.Implemented)
            .Select(item => item.Id).OrderBy(id => id, StringComparer.Ordinal).ToArray();
        Assert.Equal(new[] { "repair.disk-check", "repair.dism-restore-health", "repair.explorer-restart", "repair.microsoft-store-reset", "repair.network-configuration-reset", "repair.ntp-fix", "repair.sfc-scan" }, implemented);
    }
}
