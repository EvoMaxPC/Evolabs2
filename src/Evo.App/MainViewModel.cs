using Evo.Core.Actions;
using Evo.Core.Confirmation;
using Evo.Core.Enums;
using Evo.Core.Models;
using Evo.Core.Restore;
using Evo.Core.System;
using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Detection;
using Evo.Detection.Model;
using Evo.Engine;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Evo.Windows;
using System;
using System.Threading;
using System.Threading.Tasks;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.IO;
using System.Linq;

namespace Evo.App;

/// <summary>Modelo de vista principal. Lógica sin controles WPF.</summary>
public sealed class MainViewModel
{
    private readonly ISystemEnvironment _environment;
    private readonly WindowsDetector _detector;
    private readonly IConfirmationProvider _confirmations;
    private readonly IRestorePointService _restorePoints;
    private readonly ICommandRunner _commands;
    private readonly IRegistryAccessor? _registry;
    private readonly IServiceAccessor? _services;
    private readonly IBcdAccessor? _bcd;
    private readonly IShellAccessor? _shell;
    private readonly IReadOnlyDictionary<ActionKind, IActionExecutor> _executors;
    private readonly IReadOnlyDictionary<string, CapabilityContract> _catalog;
    /// <summary>Un diario por capacidad (indexado por Id), para que el deshacer
    /// de una fila revierta SOLO lo aplicado de esa capacidad.</summary>
    private readonly Dictionary<string, UndoJournal> _journals = new(StringComparer.Ordinal);
    private readonly Dictionary<string, CapabilityDefinition> _byCapabilityId = new(StringComparer.Ordinal);
    /// <summary>Capacidades con cambios que permanecen aplicados en esta sesión.</summary>
    private readonly HashSet<string> _appliedCapabilityIds = new(StringComparer.Ordinal);

    private MainViewModel(
        ISystemEnvironment environment,
        WindowsDetector detector,
        IConfirmationProvider confirmations,
        IRestorePointService restorePoints,
        ICommandRunner commands,
        IReadOnlyDictionary<ActionKind, IActionExecutor> executors,
        IReadOnlyDictionary<string, CapabilityContract> catalog,
        CompatibilityResult compatibility,
        IReadOnlyList<CapabilityDefinition> capabilities,
        ObservableCollection<SectionViewModel> sections,
        string resultsText,
        bool hasResults,
        bool canApplyAny,
        IRegistryAccessor? registry = null,
        IServiceAccessor? services = null,
        IBcdAccessor? bcd = null,
        IShellAccessor? shell = null)
    {
        _environment = environment;
        _detector = detector;
        _confirmations = confirmations;
        _restorePoints = restorePoints;
        _commands = commands;
        _executors = executors;
        _catalog = catalog;
        _registry = registry;

        CurrentBuild = compatibility.Build;
        UBR = compatibility.Ubr;
        EditionID = compatibility.EditionId;
        InstallationType = compatibility.InstallationType;
        IsWindowsCompatible = compatibility.IsSupported;
        CompatibilityMessage = compatibility.Reason;
        Sections = sections;
        ResultsText = resultsText;
        HasResults = hasResults;
        CanApplyAny = canApplyAny;

        _byCapabilityId = capabilities.ToDictionary(c => c.Id, StringComparer.Ordinal);
        _services = services;
        _bcd = bcd;
        _shell = shell;
    }

    /// <summary>Build detectado.</summary>
    public int CurrentBuild { get; }

    /// <summary>UBR detectado.</summary>
    public int UBR { get; }

    /// <summary>Edición detectada.</summary>
    public string EditionID { get; } = string.Empty;

    /// <summary>Tipo de instalación (Client / Server).</summary>
    public string InstallationType { get; } = string.Empty;

    /// <summary>True si Windows es compatible (cliente y build conocido).</summary>
    public bool IsWindowsCompatible { get; }

    /// <summary>Mensaje de incompatibilidad (vacío si compatible).</summary>
    public string CompatibilityMessage { get; } = string.Empty;

    /// <summary>Secciones del inventario con sus capacidades.</summary>
    public ObservableCollection<SectionViewModel> Sections { get; } = [];

    /// <summary>Texto del área de resultados.</summary>
    public string ResultsText { get; private set; } = string.Empty;

    /// <summary>True si hay resultados para mostrar.</summary>
    public bool HasResults { get; private set; }

    /// <summary>True si se puede aplicar al menos una capacidad.</summary>
    public bool CanApplyAny { get; }

    /// <summary>Indica si hay una operación en curso.</summary>
    public bool IsBusy { get; private set; }

    /// <summary>Crea el ViewModel detectando Windows y cargando el catálogo del disco.</summary>
    public static MainViewModel Create(
        ISystemEnvironment environment,
        IRegistryAccessor registry,
        IConfirmationProvider confirmations,
        IRestorePointService restorePoints,
        ICommandRunner commands,
        IBcdAccessor? bcd = null,
        IShellAccessor? shell = null)
    {
        var catalogPath = Path.Combine(AppContext.BaseDirectory, "catalog", "windows-releases.json");
        var releaseCatalog = WindowsReleaseCatalog.LoadFromFile(catalogPath);
        var detector = new WindowsDetector(environment, registry, releaseCatalog);
        var compatibility = detector.Detect();

        var capabilitiesPath = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var catalogLoader = new CatalogLoader();
        var documents = catalogLoader.LoadDirectory(capabilitiesPath);
        var capabilities = documents
            .SelectMany(d => d.Capabilities)
            .OrderBy(c => c.SectionId)
            .ThenBy(c => c.Id, StringComparer.Ordinal)
            .ToList();

        var catalogValidation = new CatalogValidator().Validate(
            new CapabilityCatalog(documents[0].Metadata, capabilities));
        if (!catalogValidation.IsValid)
            throw new InvalidDataException("Catálogo inválido: " + catalogValidation.ErrorSummary);

        var contracts = capabilities
            .ToDictionary(c => c.Id, c => c.ToContract(), StringComparer.Ordinal);

        var executors = new IActionExecutor[]
        {
            new RegistryActionExecutor(),
            new RegistryDeleteKeyExecutor(),
            new RegistryCreateKeyExecutor(),
            new ServiceActionExecutor(),
            new TaskActionExecutor(),
            new TaskCreateExecutor(),
            new ProcessActionExecutor(),
            new CommandActionExecutor(),
            new BcdActionExecutor(),
            new ShellActionExecutor(),
        }.ToDictionary(e => e.Kind, e => e);

        var sections = BuildSections(capabilities, compatibility.Build,
            compatibility.IsSupported);
        var canApplyAny = sections
            .SelectMany(s => s.Capabilities)
            .Any(c => c.IsExecutable && c.CanApply);

        return new MainViewModel(
            environment, detector, confirmations, restorePoints, commands,
            executors, contracts, compatibility, capabilities,
            sections, string.Empty, false, canApplyAny, bcd: bcd, shell: shell);
    }

    /// <summary>Crea un ViewModel para tests con datos inyectados.</summary>
    public static MainViewModel CreateForTest(
        ISystemEnvironment environment,
        CompatibilityResult compatibility,
        IReadOnlyList<CapabilityDefinition> capabilities,
        IConfirmationProvider confirmations,
        IRestorePointService restorePoints,
        ICommandRunner commands,
        IRegistryAccessor? registry = null,
        IServiceAccessor? services = null,
        IBcdAccessor? bcd = null,
        IShellAccessor? shell = null)
    {
        var executors = new IActionExecutor[]
        {
            new RegistryActionExecutor(),
            new RegistryDeleteKeyExecutor(),
            new RegistryCreateKeyExecutor(),
            new ServiceActionExecutor(),
            new TaskActionExecutor(),
            new TaskCreateExecutor(),
            new ProcessActionExecutor(),
            new CommandActionExecutor(),
            new BcdActionExecutor(),
            new ShellActionExecutor(),
        }.ToDictionary(e => e.Kind, e => e);

        var contracts = capabilities
            .ToDictionary(c => c.Id, c => c.ToContract(), StringComparer.Ordinal);

        // El detector necesita un catálogo de releases que incluya el build
        // bajo prueba, si no Preflight rechazará todo por build desconocido.
        var releaseCatalog = compatibility.Build > 0
            ? new WindowsReleaseCatalog
            {
                Releases = new List<WindowsRelease>
                {
                    new WindowsRelease
                    {
                        Id = $"win{compatibility.Build}",
                        DisplayName = $"Windows {compatibility.Build}",
                        Build = compatibility.Build,
                        BuildMin = compatibility.Build,
                        InstallationType = compatibility.InstallationType,
                        Architectures = ["x64"],
                    },
                },
            }
            : new WindowsReleaseCatalog();
        var detector = new WindowsDetector(environment, new FakeRegistryAccessor(), releaseCatalog);

        var sections = BuildSections(capabilities, compatibility.Build,
            compatibility.IsSupported);
        var canApplyAny = sections
            .SelectMany(s => s.Capabilities)
            .Any(c => c.IsExecutable && c.CanApply);

        return new MainViewModel(
            environment, detector, confirmations, restorePoints, commands,
            executors, contracts, compatibility, capabilities,
            sections, string.Empty, false, canApplyAny, registry, services, bcd, shell);
    }

    private static ObservableCollection<SectionViewModel> BuildSections(
        IReadOnlyList<CapabilityDefinition> capabilities, int currentBuild,
        bool isWindowsCompatible)
    {
        var bySection = capabilities
            .GroupBy(c => c.SectionId)
            .ToDictionary(g => g.Key, g => g.ToList());

        var sections = new ObservableCollection<SectionViewModel>();

        foreach (var sectionId in SectionTitles.Ids)
        {
            var title = SectionTitles.GetTitle(sectionId);
            var sectionCaps = bySection.TryGetValue(int.Parse(sectionId), out var caps)
                ? caps
                : new List<CapabilityDefinition>();

            var vms = sectionCaps.Select(c =>
            {
                var buildCompatible = c.SupportedBuilds.Contains(currentBuild);
                bool executable = c.State == CapabilityState.Implemented &&
                    buildCompatible && isWindowsCompatible;

                string notExecutableReason;
                if (c.State != CapabilityState.Implemented)
                    notExecutableReason = "Especificada: aún no disponible";
                else if (!buildCompatible)
                    notExecutableReason = "Build no soportado";
                else
                    notExecutableReason = string.Empty;

                return new CapabilityViewModel
                {
                    Id = c.Id,
                    Name = c.Name,
                    Description = c.Description,
                    SectionId = c.SectionId.ToString(),
                    Risk = c.Risk,
                    SecurityImpact = c.SecurityImpact ?? Evo.Core.Enums.SecurityImpact.Neutral,
                    Privilege = c.Privilege,
                    State = c.State,
                    Restore = c.Restore,
                    Confirmation = c.Confirmation,
                    SupportedBuilds = c.SupportedBuilds,
                    IsBuildCompatible = buildCompatible,
                    IsExecutable = executable,
                    NotExecutableReason = notExecutableReason,
                };
            });

            sections.Add(new SectionViewModel
            {
                SectionId = sectionId,
                Title = title,
                Capabilities = new ObservableCollection<CapabilityViewModel>(vms),
            });
        }

        return sections;
    }

    /// <summary>Simula (DryRun) una capacidad.</summary>
    public async Task<MainViewModel> SimulateAsync(CapabilityViewModel capability, CancellationToken cancellationToken = default)
    {
        if (!IsWindowsCompatible) return this;
        if (!capability.CanSimulate) return this;
        if (IsBusy)
        {
            AppendResult("Hay otra operación en curso; esperá a que termine.");
            return this;
        }

        IsBusy = true;
        try
        {
            try
            {
                var prepared = PrepareExecution(capability, ExecutionMode.DryRun);
                if (prepared is null)
                    return this;

                var summary = await Task.Run(async () => await prepared.Coordinator.ExecuteAsync(prepared.Plan, ExecutionMode.DryRun, prepared.Context, cancellationToken));
                AppendResult(summary);
            }
            catch (OperationCanceledException)
            {
                AppendResult("Operación cancelada.");
            }
        }
        finally
        {
            IsBusy = false;
        }

        return this;
    }

    /// <summary>Aplica (Execute) una capacidad.</summary>
    public async Task<MainViewModel> ApplyAsync(CapabilityViewModel capability, CancellationToken cancellationToken = default)
    {
        if (!IsWindowsCompatible) return this;
        if (!capability.CanApply) return this;
        if (IsBusy)
        {
            AppendResult("Hay otra operación en curso; esperá a que termine.");
            return this;
        }

        IsBusy = true;
        try
        {
            try
            {
                var prepared = PrepareExecution(capability, ExecutionMode.Execute);
                if (prepared is null)
                    return this;

                bool requiereRestauracion = capability.Restore == RestoreLevel.RestorePoint
                    || ConfirmationLadder.RequiresRestorePoint(capability.Confirmation);

                ExecutionSummary? summary = await Task.Run(async () =>
                {
                    if (requiereRestauracion)
                    {
                        var disponible = await _restorePoints.IsAvailableAsync(cancellationToken);
                        if (!disponible)
                            return null;
                    }

                    return await prepared.Coordinator.ExecuteAsync(prepared.Plan, ExecutionMode.Execute, prepared.Context, cancellationToken);
                });

                if (summary is null)
                {
                    AppendResult($"Requiere punto de restauración y la Protección del sistema no está disponible ({capability.Id}).");
                    return this;
                }

                TrackAppliedCapability(capability.Id, summary);
                AppendResult(summary);
            }
            catch (OperationCanceledException)
            {
                AppendResult("Operación cancelada.");
            }
        }
        finally
        {
            IsBusy = false;
        }

        return this;
    }

    /// <summary>Deshace lo aplicado de una sola capacidad (su fila). Revierte
    /// SOLO las entradas de su propio diario, no las de otras capacidades.</summary>
    public async Task<MainViewModel> UndoAsync(string capabilityId, CancellationToken cancellationToken = default)
    {
        if (!IsWindowsCompatible) return this;
        if (IsBusy)
        {
            AppendResult("Hay otra operación en curso; esperá a que termine.");
            return this;
        }

        if (!_journals.TryGetValue(capabilityId, out var journal) || journal.IsEmpty)
        {
            AppendResult("No hay nada para deshacer");
            return this;
        }

        IsBusy = true;
        try
        {
            try
            {
                // Cancelar antes de iniciar el deshacer no debe mutar nada. Una
                // vez iniciado, el rollback se completa: interrumpirlo a mitad
                // podría dejar el sistema en un estado intermedio.
                cancellationToken.ThrowIfCancellationRequested();

                var context = new UndoContext(
                    _registry ?? new WindowsRegistryAccessor(),
                    _services ?? new WindowsServiceAccessor(),
                    new UnavailableTaskAccessor(),
                    new WindowsProcessAccessor(),
                    _commands,
                    dryRun: false,
                    bcd: _bcd);

                var report = await Task.Run(
                    async () => await journal.RollbackAsync(context),
                    cancellationToken);

                // Sólo un deshacer completo libera las dependencias y los
                // conflictos. Si queda algo fallido o no reversible, la
                // capacidad sigue contando como aplicada.
                if (report.Failed.Count == 0 && report.NotReversible.Count == 0)
                {
                    _appliedCapabilityIds.Remove(capabilityId);
                }

                var lines = new List<string>();
                if (report.Restored.Count > 0)
                {
                    lines.Add($"Se deshizo: {report.Restored.Count} cambio(s) de {capabilityId}");
                }
                if (report.Failed.Count > 0)
                {
                    lines.Add($"Fallo al deshacer: {string.Join(" | ", report.Errors)}");
                }
                if (report.Restored.Count == 0 && report.Failed.Count == 0 && report.NotReversible.Count == 0)
                {
                    lines.Add("No hay nada para deshacer");
                }

                AppendRollbackReport(lines, report, string.Empty);
                lines.Add(string.Empty);
                AppendResult(string.Join(Environment.NewLine, lines));
            }
            catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
            {
                AppendResult("Operación cancelada.");
            }
        }
        finally
        {
            IsBusy = false;
        }

        return this;
    }

    /// <summary>
    /// Registra sólo cambios que siguen aplicados. Un rollback completo no
    /// debe marcar la capacidad; uno parcial o fallido sí debe conservarla
    /// para que los conflictos sigan bloqueando operaciones incompatibles.
    /// </summary>
    private void TrackAppliedCapability(string capabilityId, ExecutionSummary summary)
    {
        if (summary.Mode != ExecutionMode.Execute ||
            !summary.Mutated ||
            summary.RollbackOutcome == RollbackOutcome.RolledBack)
        {
            return;
        }

        _appliedCapabilityIds.Add(capabilityId);
    }

    /// <summary>Obtiene (o crea si no existe) el diario de la capacidad dada.</summary>
    private UndoJournal JournalFor(string capabilityId)
    {
        if (!_journals.TryGetValue(capabilityId, out var journal))
        {
            journal = new UndoJournal();
            _journals[capabilityId] = journal;
        }

        return journal;
    }

    private PreparedExecution? PrepareExecution(CapabilityViewModel capability, ExecutionMode mode)
    {
        if (!_byCapabilityId.TryGetValue(capability.Id, out var definition))
            return null;

        foreach (var accion in definition.Actions)
        {
            if (accion is TaskAction)
            {
                AppendResult($"{capability.Name}: no disponible todavía (tareas programadas).");
                return null;
            }
        }

        var contract = definition.ToContract();
        var steps = definition.Actions
            .Select((a, i) => new PlannedStep
            {
                Order = a.Order,
                Description = a.Description,
                Action = a,
            })
            .OrderBy(s => s.Order)
            .ToList();

        var plan = new ExecutionPlan(contract, steps);
        var coordinator = new EngineCoordinator(
            _environment, _detector, _executors.Values,
            catalog: _catalog.Values,
            restorePoints: _restorePoints,
            confirmations: _confirmations);

        var journal = JournalFor(capability.Id);

        var context = new ActionContext
        {
            Registry = _registry ?? new WindowsRegistryAccessor(),
            Services = _services ?? new WindowsServiceAccessor(),
            Tasks = new UnavailableTaskAccessor(),
            Processes = new WindowsProcessAccessor(),
            Commands = _commands,
            Mode = mode,
            Journal = journal,
            CapabilityId = capability.Id,
            AppliedCapabilityIds = _appliedCapabilityIds.ToArray(),
            Bcd = _bcd,
            Shell = _shell,
        };

        return new PreparedExecution(coordinator, plan, context);
    }

    private sealed record PreparedExecution(EngineCoordinator Coordinator, ExecutionPlan Plan, ActionContext Context);


    private void AppendResult(ExecutionSummary summary)
    {
        var lines = new List<string>
        {
            $"[{summary.Mode}] {summary.CapabilityId}",
            $"  Acciones: {summary.TotalActions} | Éxito: {summary.Succeeded} | Fallo: {summary.Failed} | Omitido: {summary.Skipped}",
        };

        if (summary.Blocked)
            lines.Add($"  Bloqueado: {summary.BlockedReason}");
        if (summary.Aborted)
            lines.Add($"  Abortado: {summary.AbortedReason}");
        if (!string.IsNullOrEmpty(summary.RestorePointId))
            lines.Add($"  Punto de restauración: {summary.RestorePointId}");
        if (summary.RollbackOutcome != RollbackOutcome.None)
            lines.Add($"  RollbackOutcome: {DescribeRollbackOutcome(summary.RollbackOutcome)}");
        if (summary.RollbackReport is not null)
            AppendRollbackReport(lines, summary.RollbackReport, "  ");
        if (summary.Mode == ExecutionMode.Execute && summary.Succeeded == 0 && summary.Failed == 0 && summary.Skipped > 0)
            lines.Add("  Nada que cambiar: el sistema ya estaba en el estado pedido.");

        foreach (var r in summary.Results)
        {
            lines.Add($"  - {r.ActionKey}: {r.Status}");
            if (!string.IsNullOrEmpty(r.ErrorMessage))
                lines.Add($"      Error: {r.ErrorMessage}");
        }

        lines.Add(string.Empty);
        AppendResult(string.Join(Environment.NewLine, lines));
    }

    private static string DescribeRollbackOutcome(RollbackOutcome outcome) => outcome switch
    {
        RollbackOutcome.RolledBack => "RolledBack — todos los cambios se deshicieron",
        RollbackOutcome.RolledBackWithUnrestorable =>
            "RolledBackWithUnrestorable — hay cambios que permanecen aplicados",
        RollbackOutcome.PartiallyRolledBack =>
            "PartiallyRolledBack — sólo algunos cambios se deshicieron",
        RollbackOutcome.RollbackFailed =>
            "RollbackFailed — no se pudo deshacer ningún cambio",
        _ => outcome.ToString(),
    };

    private static void AppendRollbackReport(
        List<string> lines, RollbackReport report, string indent)
    {
        lines.Add($"{indent}Restaurados: {report.Restored.Count} | " +
            $"No reversibles: {report.NotReversible.Count} | Fallidos: {report.Failed.Count}");

        if (report.NotReversible.Count > 0)
        {
            lines.Add($"{indent}ATENCIÓN: {report.NotReversible.Count} cambio(s) " +
                "permanecen aplicados porque no tienen deshacer automático.");
        }

        foreach (var item in report.NotReversible)
        {
            lines.Add($"{indent}  No reversible: {item.ActionKey} — {item.Description}");
            if (!string.IsNullOrWhiteSpace(item.FailureMessage))
                lines.Add($"{indent}    Detalle: {item.FailureMessage}");
        }

        if (report.Failed.Count > 0)
            lines.Add($"{indent}ERROR: {report.Failed.Count} cambio(s) no se deshicieron.");

        foreach (var item in report.Failed)
        {
            lines.Add($"{indent}  Fallido: {item.ActionKey} — {item.Description}");
            if (!string.IsNullOrWhiteSpace(item.FailureMessage))
                lines.Add($"{indent}    Detalle: {item.FailureMessage}");
        }
    }

    /// <summary>Añade un error inesperado sin sustituir los resultados anteriores.</summary>
    public void AppendError(Exception exception)
    {
        ArgumentNullException.ThrowIfNull(exception);
        AppendResult($"Error: {exception.Message}");
    }

    private void AppendResult(string text)
    {
        ResultsText = ResultsText + text + Environment.NewLine;
        HasResults = true;
    }
}
