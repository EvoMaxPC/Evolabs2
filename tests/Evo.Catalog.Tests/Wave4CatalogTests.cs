using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Evo.Core.Models;
using Xunit;

namespace Evo.Catalog.Tests;

/// <summary>
/// Paso 11 — el validador conoce las acciones nuevas (ADR-0005) y las
/// capacidades que se cerraron siguen cumpliendo ADR-0003.
/// </summary>
/// <remarks>
/// Los rechazos se comprueban contra <see cref="CatalogValidator"/> con
/// definiciones construidas en memoria: no se toca el catálogo real, y cada
/// campo obligatorio tiene su caso. La carga y la aceptación se comprueban
/// contra los ficheros reales de <c>catalog/capabilities/</c>.
/// </remarks>
public sealed class Wave4CatalogTests
{
    private static readonly int[] KnownBuilds = [19045, 22631, 26100, 26200];

    private static IReadOnlyList<CapabilityDefinition> LoadAll() =>
        new CatalogLoader()
            .LoadDirectory(Path.Combine(AppContext.BaseDirectory, "capabilities"))
            .SelectMany(d => d.Capabilities)
            .ToList();

    private static CapabilityDefinition Definition(string id) =>
        LoadAll().SingleOrDefault(d => d.Id == id)
        ?? throw new InvalidOperationException($"No está '{id}' en el catálogo.");

    // ------------------------------------------------------------- validador
    /// <summary>T4: el validador RECHAZA los borrados de clave mal declarados
    /// (sin ruta o con comodines) y ACEPTA el del catálogo real.</summary>
    [Fact]
    public void TestWave4Catalog_ValidatorRejectsMalformedKeyDeletions()
    {
        var withoutPath = Validate(Single(DeleteKey(keyPath: " ")));
        Assert.Contains(withoutPath.Errors, e => e.Message.Contains("sin 'keyPath'", StringComparison.Ordinal));

        var wildcard = Validate(Single(DeleteKey(keyPath: @"SOFTWARE\Evo\*")));
        Assert.Contains(wildcard.Errors, e => e.Message.Contains("comodín", StringComparison.Ordinal));

        var ok = Validate(Single(DeleteKey(keyPath: @"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Desktop\NameSpace\{f874310e-b6b7-47dc-bc84-b9e6b38f5903}")));
        Assert.True(ok.IsValid, ok.ErrorSummary);

        // Y el del catálogo real pasa el validador.
        // Paso 12c: explorer.home.hide y explorer.home.restore tienen ConflictsWith
        // simétrico, así que el validador las necesita juntas para resolver la
        // referencia (R-REF).
        var real = Definition("explorer.home.hide").Actions.OfType<RegistryDeleteKeyAction>().Single();
        Assert.False(real.Recursive);
        Assert.StartsWith(@"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Desktop\NameSpace",
            real.KeyPath, StringComparison.Ordinal);
        Assert.True(new CatalogValidator(KnownBuilds).Validate(
            CatalogOf(new[] { Definition("explorer.home.hide"), Definition("explorer.home.restore") })).IsValid);
    }

    /// <summary>T4: el validador RECHAZA las tareas incompletas o con
    /// desencadenantes/horas/niveles que el motor no sabe aplicar.</summary>
    [Theory]
    [InlineData("execute")]
    [InlineData("taskName")]
    [InlineData("userId")]
    [InlineData("runLevel")]
    [InlineData("trigger")]
    public void TestWave4Catalog_ValidatorRejectsIncompleteTasks(string field)
    {
        var action = NewTask();
        action = field switch
        {
            "execute" => action with { Execute = " " },
            "taskName" => action with { TaskName = "" },
            "userId" => action with { UserId = " " },
            "runLevel" => action with { RunLevel = "" },
            _ => action with { Trigger = "" },
        };

        var report = Validate(Single(action));
        Assert.False(report.IsValid);
        Assert.Contains(report.Errors, e => e.Rule == "R-ACTION");
    }

    /// <summary>T4: desencadenante desconocido, Daily sin hora, hora mal formada
    /// y nivel de ejecución inventado se rechazan con su mensaje propio.</summary>
    [Fact]
    public void TestWave4Catalog_ValidatorRejectsBadTriggersAndTimes()
    {
        var cases = new (TaskCreateAction Action, string Fragment)[]
        {
            (NewTask() with { Trigger = "Weekly" }, "sólo Daily y OnLogon"),
            (NewTask() with { TriggerAt = null }, "sin 'triggerAt'"),
            (NewTask() with { TriggerAt = "25:00" }, "'triggerAt' inválido"),
            (NewTask() with { TriggerAt = "00-30" }, "'triggerAt' inválido"),
            (NewTask() with { RunLevel = "System" }, "'runLevel'"),
        };

        foreach (var (action, fragment) in cases)
        {
            var report = Validate(Single(action));
            Assert.False(report.IsValid);
            Assert.Contains(report.Errors, e => e.Message.Contains(fragment, StringComparison.Ordinal));
        }

        // Las dos formas legítimas (Daily con hora y OnLogon sin hora) pasan.
        Assert.True(Validate(Single(NewTask())).IsValid);
        var logon = NewTask() with { Trigger = "OnLogon", TriggerAt = null, RunLevel = "Limited" };
        Assert.True(Validate(Single(logon)).IsValid);
    }

    /// <summary>T1: un servicio declara UNA cosa. Cambiar el arranque exige
    /// 'startupType'; arrancar o parar no lo admite (serían dos efectos con un
    /// solo deshacer).</summary>
    [Fact]
    public void TestWave4Catalog_ValidatorKeepsServiceOperationsSeparate()
    {
        var withoutStartup = Validate(Single(new ServiceAction
        {
            Order = 1,
            Description = "lfsvc",
            ServiceName = "lfsvc",
            Operation = ServiceOperation.SetStartupType,
        }));
        Assert.False(withoutStartup.IsValid);
        Assert.Contains(withoutStartup.Errors, e => e.Message.Contains("sin 'startupType'", StringComparison.Ordinal));

        var startWithStartup = Validate(Single(new ServiceAction
        {
            Order = 1,
            Description = "w32time",
            ServiceName = "w32time",
            Operation = ServiceOperation.Start,
            StartupType = "Automatic",
        }));
        Assert.False(startWithStartup.IsValid);
        Assert.Contains(startWithStartup.Errors, e => e.Message.Contains("no cambia el tipo de inicio", StringComparison.Ordinal));

        var ok = Validate(Single(new ServiceAction
        {
            Order = 1,
            Description = "w32time",
            ServiceName = "w32time",
            Operation = ServiceOperation.Start,
        }));
        Assert.True(ok.IsValid, ok.ErrorSummary);
    }

    // ----------------------------------------------------- capacidades cerradas
    /// <summary>T2: `system.registry-backup.enable` declara registro + tarea y
    /// sigue cumpliendo ADR-0003. Paso 12 (R1/R3): el pin ejecuta el script con
    /// `-RunLevel Highest` y el motor no expresa el nivel de la tarea, así que la
    /// capacidad vuelve a Specified y sube de Safe a Low con SimpleClick.</summary>
    [Fact]
    public void TestWave4Catalog_RegistryBackupDeclaresItsTaskAndStaysSpecified()
    {
        var definition = Definition("system.registry-backup.enable");

        Assert.Equal(CapabilityState.Specified, definition.State);
        Assert.Contains("FUERA DE ESTA CAPACIDAD (R1)", definition.Description, StringComparison.Ordinal);
        Assert.Equal(Reversibility.Reversible, definition.Reversibility);
        Assert.Equal(RestoreLevel.SessionUndo, definition.Restore);
        Assert.Empty(CapabilityRules.Validate(definition.ToContract()));

        // R3: instala una tarea como SYSTEM; nunca Safe ni sin confirmación.
        Assert.NotEqual(RiskLevel.Safe, definition.Risk);
        Assert.NotEqual(ConfirmationType.None, definition.Confirmation);

        // 2 valores + 1 tarea, en ese orden y con órdenes consecutivas.
        Assert.Equal(new[] { 1, 2, 3 }, definition.Actions.Select(a => a.Order).ToArray());
        Assert.Equal(2, definition.Actions.OfType<RegistryAction>().Count());
        var task = Assert.Single(definition.Actions.OfType<TaskCreateAction>());
        Assert.Equal(@"\", task.TaskPath);
        Assert.Equal("AutoRegBackup", task.TaskName);
        Assert.Equal("System", task.UserId);
        Assert.Equal("Highest", task.RunLevel);
        Assert.Contains("RegIdleBackup", task.Arguments, StringComparison.Ordinal);
        Assert.Equal(PrivilegeLevel.Admin, definition.Privilege);
    }

    /// <summary>T2: `system.time.ntp-servers` arranca w32time y declara el
    /// registro (NtpServer, Type). El pin además ejecuta w32tm /config /update
    /// y /resync, comandos de máquina para los que el motor no tiene accion
    /// equivalente; por regla R1 (paso 12h) la capacidad es Specified y se
    /// declara en la descripción lo que queda fuera (REQ-002: no se calla).</summary>
    [Fact]
    public void TestWave4Catalog_TimeServersStartTheServiceAndSayWhatIsLeftOut()
    {
        var definition = Definition("system.time.ntp-servers");

        Assert.Equal(CapabilityState.Specified, definition.State);
        var start = Assert.Single(definition.Actions.OfType<ServiceAction>());
        Assert.Equal("w32time", start.ServiceName);
        Assert.Equal(ServiceOperation.Start, start.Operation);
        Assert.Null(start.StartupType);

        // Lo que NO se declara sigue escrito (REQ-002: no se calla un hueco).
        Assert.Contains("w32tm /config /update", definition.Description, StringComparison.Ordinal);
        Assert.Contains("w32tm /resync", definition.Description, StringComparison.Ordinal);
        Assert.Contains("sin inversa", definition.Description, StringComparison.Ordinal);
        Assert.Empty(CapabilityRules.Validate(definition.ToContract()));
    }

    /// <summary>T0-d/T2: la ubicación declara el tipo de inicio y la parada de
    /// lfsvc y MapsBroker (ambas expresables), y su privilegio sigue en Admin.</summary>
    [Fact]
    public void TestWave4Catalog_LocationDeclaresStartupTypeAndStop()
    {
        var definition = Definition("system.location.consent-deny");
        var services = definition.Actions.OfType<ServiceAction>().ToList();

        Assert.Equal(4, services.Count);
        Assert.Equal(new[] { "lfsvc", "lfsvc", "MapsBroker", "MapsBroker" },
            services.Select(s => s.ServiceName).ToArray());
        // Orden elegido por el deshacer LIFO: tipo de inicio después de la parada.
        Assert.Equal(
            new[]
            {
                ServiceOperation.Stop, ServiceOperation.SetStartupType,
                ServiceOperation.Stop, ServiceOperation.SetStartupType,
            },
            services.Select(s => s.Operation).ToArray());
        Assert.All(
            services.Where(s => s.Operation == ServiceOperation.SetStartupType),
            s => Assert.Equal("Disabled", s.StartupType));
        Assert.Equal(PrivilegeLevel.Admin, definition.Privilege);
        Assert.Equal(Reversibility.Reversible, definition.Reversibility);
        Assert.Equal(RestoreLevel.SessionUndo, definition.Restore);
        Assert.Empty(CapabilityRules.Validate(definition.ToContract()));
        // La procedencia cita la línea medida del pin, no una impresión.
        Assert.Contains("Atlas.Privacy/Domain/Location.ps1:113", definition.Provenance,
            StringComparison.Ordinal);
    }

    /// <summary>PASO D-A: `system.tray.battery-percentage` (WinUtil,
    /// config/tweaks.json:1395) es `Implemented`: una acción `registry Set`
    /// que activa el porcentaje de batería en la bandeja del sistema.</summary>
    [Fact]
    public void TestWave4Catalog_BatteryPercentageImplemented()
    {
        var definition = Definition("system.tray.battery-percentage");
        Assert.Equal(CapabilityState.Implemented, definition.State);
        Assert.Equal(PrivilegeLevel.User, definition.Privilege);
        Assert.Equal(Reversibility.Reversible, definition.Reversibility);
        Assert.Equal(RestoreLevel.SessionUndo, definition.Restore);

        var registry = definition.Actions.OfType<RegistryAction>().ToList();
        Assert.Single(registry);
        var action = registry[0];
        Assert.Equal(RegistryOperation.Set, action.Operation);
        Assert.Equal(RegistryHiveKind.CurrentUser, action.Hive);
        Assert.Equal(@"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", action.KeyPath);
        Assert.Equal("IsBatteryPercentageEnabled", action.ValueName);
        Assert.Equal("1", action.Value);
        Assert.Contains("WPFToggleBatteryPercentage", definition.Provenance,
            StringComparison.Ordinal);
        Assert.Empty(CapabilityRules.Validate(definition.ToContract()));
    }

    /// <summary>T1/T2: el JSON de las acciones nuevas se deserializa con el
    /// discriminador exacto que espera el motor, y sólo con esos campos.</summary>
    [Fact]
    public void TestWave4Catalog_NewActionTypesRoundTripThroughTheLoader()
    {
        const string json = """
        {
          "metadata": { "version": "1.0.0", "schemaVersion": 1, "provenance": "test", "generatedBy": "test" },
          "capabilities": [
            {
              "id": "test.wave4.roundtrip",
              "name": "Prueba",
              "description": "prueba",
              "sectionId": 9,
              "risk": "Safe",
              "securityImpact": "Neutral",
              "privilege": "Admin",
              "restore": "SessionUndo",
              "reversibility": "Reversible",
              "confirmation": "None",
              "state": "Implemented",
              "variants": ["Evo"],
              "supportedBuilds": [19045],
              "actions": [
                { "type": "registryDeleteKey", "order": 1, "description": "borrar", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Evo\\X", "recursive": false },
                { "type": "taskCreate", "order": 2, "description": "crear", "taskPath": "\\", "taskName": "T", "execute": "schtasks", "arguments": "/run", "trigger": "Daily", "triggerAt": "00:30", "userId": "System", "runLevel": "Highest", "overwrite": true }
              ]
            }
          ]
        }
        """;

        var document = new CatalogLoader().LoadFromText(json);
        var actions = document.Capabilities.Single().Actions;

        var deleteKey = Assert.IsType<RegistryDeleteKeyAction>(actions[0]);
        Assert.Equal(ActionKind.RegistryDeleteKey, deleteKey.Kind);
        Assert.Equal(RegistryHiveKind.LocalMachine, deleteKey.Hive);
        Assert.False(deleteKey.Recursive);

        var task = Assert.IsType<TaskCreateAction>(actions[1]);
        Assert.Equal(ActionKind.TaskCreate, task.Kind);
        Assert.True(task.Overwrite);
        Assert.Equal("00:30", task.TriggerAt);

        // El cargador ignora propiedades desconocidas (política documentada en
        // CatalogLoader): una acción nueva no puede colarse como si existiera.
        var unknown = json.Replace("\"recursive\": false", "\"recursive\": false, \"line\": 42",
            StringComparison.Ordinal);
        var again = new CatalogLoader().LoadFromText(unknown);
        Assert.IsType<RegistryDeleteKeyAction>(again.Capabilities.Single().Actions[0]);
    }

    private static readonly string[] Section14RepairIds =
    [
        "privacy.telemetry.no-telemetry-package",
        "repair.disk-check",
        "repair.dism-restore-health",
        "repair.dns-benchmark",
        "repair.edge-state-detection",
        "repair.environment-report",
        "repair.explorer-restart",
        "repair.installed-appx-detection",
        "repair.microsoft-store-reset",
        "repair.network-adapter-defaults",
        "repair.network-configuration-reset",
        "repair.ntp-fix",
        "repair.package-log-summary",
        "repair.process-explorer-install-removal",
        "repair.recent-logs",
        "repair.safe-mode",
        "repair.service-state-backup",
        "repair.service-state-restoration",
        "repair.sfc-scan",
        "repair.system-health-check",
        "repair.tweak-state-detection",
        "repair.windows-installer-errors",
        "repair.winget-reinstall",
        "repair.winget-trust-verification",
    ];

    [Fact]
    public void TestWave4Catalog_Section14HasOnlyTheThreeImplementedCommands()
    {
        var all = LoadAll().ToDictionary(d => d.Id, StringComparer.Ordinal);
        var implementedCommands = new HashSet<string>(StringComparer.Ordinal)
        {
            "repair.disk-check", "repair.dism-restore-health", "repair.sfc-scan",
            "repair.microsoft-store-reset", "repair.network-configuration-reset", "repair.ntp-fix",
            "repair.explorer-restart",
        };
        Assert.Equal(24, Section14RepairIds.Length);
        Assert.Equal(24, all.Values.Count(d => d.SectionId == 14));
        foreach (var id in Section14RepairIds)
        {
            Assert.Equal(14, all[id].SectionId);
            if (implementedCommands.Contains(id))
            {
                Assert.Equal(CapabilityState.Implemented, all[id].State);
                Assert.NotEmpty(all[id].Actions);
                Assert.All(all[id].Actions, a => Assert.True(a is CommandAction or ServiceAction or ShellAction));
                if (id == "repair.network-configuration-reset") Assert.Equal(2, all[id].Actions.Count);
                else if (id == "repair.ntp-fix") Assert.Equal(5, all[id].Actions.Count);
                else Assert.Single(all[id].Actions);
            }
            else
            {
                Assert.Equal(CapabilityState.Specified, all[id].State);
                Assert.Empty(all[id].Actions);
            }
        }
    }

    /// <summary>
    /// Barrido de TODO el catálogo (265). Existe porque cada oleada enumera sólo  // DESVIACIÓN etapa 21: 238→265 // DESVIACIÓN etapa 22: 253→265
    /// sus ids: si una capacidad se colara fuera de las listas (o una oleada
    /// dejara de enumerar la suya), ningún test se enteraría. Aquí se exige que
    /// las 169 cumplan lo mismo, sin listas de ids de por medio.
    /// </summary>
    [Fact]
    public void TestWave4Catalog_EveryCapabilityInTheCatalogMeetsTheSameInvariants()
    {
        var all = LoadAll();
        Assert.Equal(265, all.Count);  // DESVIACIÓN P21-5: 238→265 // DESVIACIÓN etapa 22: 253→265

        // Las siete secciones cerradas, ni una capacidad fuera de ellas.
        var sections = all.Select(d => d.SectionId).Distinct().OrderBy(s => s).ToArray();
        Assert.Equal(new[] { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 }, sections);  // DESVIACIÓN etapa 21: 12→13 secciones (agrega 7)  // DESVIACIÓN etapa 22: 13→14 secciones (agrega 6)

        var report = new CatalogValidator(KnownBuilds).Validate(
            new CapabilityCatalog(new CatalogMetadata { Version = "1.0.0", SchemaVersion = 1 }, all));
        Assert.True(report.IsValid, report.ErrorSummary);

        foreach (var definition in all)
        {
            Assert.Contains(definition.State,
                new[] { CapabilityState.Implemented, CapabilityState.Specified });
            // R1: una capacidad Implemented siempre expresa al menos una acción.
            // Una capacidad Specified puede quedar sin acciones cuando el pin
            // solo declara efectos no expresables por el motor (MachineAction).
            if (definition.State == CapabilityState.Implemented)
                Assert.NotEmpty(definition.Actions);
            Assert.NotNull(definition.Reversibility);
            Assert.False(string.IsNullOrWhiteSpace(definition.Provenance));
            Assert.Empty(CapabilityRules.Validate(definition.ToContract()));
            Assert.Equal(
                Enumerable.Range(1, definition.Actions.Count),
                definition.Actions.Select(a => a.Order).OrderBy(o => o));
        }
    }

    // ------------------------------------------------------------ CreateKey
    /// <summary>T5: el validador RECHAZA las creaciones de clave mal declaradas
    /// (sin ruta o con comodines) y ACEPTA la del catálogo real.</summary>
    [Fact]
    public void TestWave4Catalog_ValidatorRejectsMalformedKeyCreations()
    {
        var withoutPath = Validate(Single(CreateKey(keyPath: " ")));
        Assert.Contains(withoutPath.Errors, e => e.Message.Contains("sin 'keyPath'", StringComparison.Ordinal));

        var wildcard = Validate(Single(CreateKey(keyPath: @"SOFTWARE\Evo\*")));
        Assert.Contains(wildcard.Errors, e => e.Message.Contains("comodín", StringComparison.Ordinal));

        var ok = Validate(Single(CreateKey(keyPath: @"SYSTEM\CurrentControlSet\Control\Network\NewNetworkWindowOff")));
        Assert.True(ok.IsValid, ok.ErrorSummary);

        // Y el del catálogo real pasa el validador, con la ruta del pin.
        var real = Assert.Single(Definition("system.network.location-wizard.disable")
            .Actions.OfType<RegistryCreateKeyAction>());
        Assert.Equal(@"SYSTEM\CurrentControlSet\Control\Network\NewNetworkWindowOff",
            real.KeyPath);
        Assert.Equal(RegistryHiveKind.LocalMachine, real.Hive);
        Assert.True(new CatalogValidator(KnownBuilds).Validate(
            CatalogOf(Definition("system.network.location-wizard.disable"))).IsValid);
    }

    /// <summary>Paso 12 (T2): `explorer.home.restore` es la inversa exacta de
    /// `explorer.home.hide` y declara las tres operaciones del estado `Enable`
    /// del pin (AddKey + Delete + Set), ninguna del estado contrario.</summary>
    [Fact]
    public void TestWave4Catalog_HomeRestoreIsTheExactInverseOfHomeHide()
    {
        var restore = Definition("explorer.home.restore");
        var hide = Definition("explorer.home.hide");

        Assert.Equal(CapabilityState.Implemented, restore.State);
        Assert.Equal(CapabilityState.Implemented, hide.State);
        Assert.Equal(RestoreLevel.SessionUndo, restore.Restore);
        Assert.Equal(Reversibility.Reversible, restore.Reversibility);

        // Las tres operaciones, en el orden del pin: crear la clave, borrar el
        // valor del CLSID de usuario y dejar LaunchTo=0.
        Assert.Equal(new[] { 1, 2, 3 }, restore.Actions.Select(a => a.Order).OrderBy(o => o).ToArray());
        var create = Assert.Single(restore.Actions.OfType<RegistryCreateKeyAction>());
        Assert.Contains("{f874310e-b6b7-47dc-bc84-b9e6b38f5903}", create.KeyPath, StringComparison.Ordinal);
        Assert.Equal(@"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Desktop\NameSpace",
            create.KeyPath[..create.KeyPath.LastIndexOf('\\')]);
        Assert.Equal(RegistryHiveKind.LocalMachine, create.Hive);

        // Se busca por nombre, no por índice: `Actions` es polimórfica y el
        // orden del array no es el contrato (el contrato es `Order`).
        var actions = restore.Actions.OfType<RegistryAction>().ToList();
        Assert.Equal(2, actions.Count);
        var unpin = Assert.Single(actions, a => a.ValueName == "System.IsPinnedToNameSpaceTree");
        Assert.Equal(RegistryOperation.Delete, unpin.Operation);
        var launch = Assert.Single(actions, a => a.ValueName == "LaunchTo");
        Assert.Equal(RegistryOperation.Set, launch.Operation);
        Assert.Equal("0", launch.Value);

        // Y son la inversa la una de la otra: `hide` BORRA la clave que `restore`
        // crea, y ninguna de las dos declara el estado contrario de su toggle.
        var delete = Assert.Single(hide.Actions.OfType<RegistryDeleteKeyAction>());
        Assert.Equal(create.KeyPath, delete.KeyPath);
        Assert.Equal(create.Hive, delete.Hive);
        Assert.Empty(hide.Actions.OfType<RegistryCreateKeyAction>());
        Assert.Contains("ledger_refs: atlas:toggle:Home", restore.Provenance, StringComparison.Ordinal);
        Assert.Equal(new[] { 22631, 26100, 26200 }, restore.SupportedBuilds.OrderBy(b => b).ToArray());
    }

    /// <summary>Paso 12 (T2): la creación de clave de la sección 9 escribe en HKLM
    /// y por tanto pide Admin; y su línea del pin va en la procedencia, no en la
    /// acción (el contrato de `CapabilityAction` sigue cerrado).</summary>
    [Fact]
    public void TestWave4Catalog_NetworkLocationWizardCoversItsManifestLine()
    {
        var definition = Definition("system.network.location-wizard.disable");

        Assert.Equal(CapabilityState.Implemented, definition.State);
        Assert.Equal(PrivilegeLevel.Admin, definition.Privilege);
        Assert.Single(definition.Actions);
        var create = Assert.Single(definition.Actions.OfType<RegistryCreateKeyAction>());
        Assert.Equal("NewNetworkWindowOff", create.KeyPath.Split('\\')[^1]);
        Assert.Equal(@"SYSTEM\CurrentControlSet\Control\Network", create.KeyPath[..create.KeyPath.LastIndexOf('\\')]);

        // La cita al manifiesto es la que cierra el `pending` del mapa upstream.
        Assert.Contains("atlas:manifest:qol/shell/disable-network-location-wizard",
            definition.Provenance, StringComparison.Ordinal);
        Assert.Contains("disable-network-location-wizard.psd1:5", definition.Provenance,
            StringComparison.Ordinal);
    }

    /// <summary>T5: el cargador acepta el discriminante <c>registryCreateKey</c> y
    /// lo materializa como <see cref="RegistryCreateKeyAction"/>.</summary>
    [Fact]
    public void TestWave4Catalog_LoaderReadsKeyCreationActions()
    {
        const string json = """
        {
          "metadata": { "version": "1.0.0", "schemaVersion": 1 },
          "capabilities": [
            {
              "id": "test.wave4.createkey",
              "name": "Prueba",
              "description": "prueba",
              "sectionId": 9,
              "risk": "Safe",
              "securityImpact": "Neutral",
              "privilege": "Admin",
              "restore": "SessionUndo",
              "reversibility": "Reversible",
              "confirmation": "None",
              "state": "Implemented",
              "variants": ["Evo"],
              "supportedBuilds": [19045],
              "actions": [
                { "type": "registryCreateKey", "order": 1, "description": "crear", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Evo\\Y" }
              ]
            }
          ]
        }
        """;

        var document = new CatalogLoader().LoadFromText(json);
        var action = Assert.IsType<RegistryCreateKeyAction>(
            document.Capabilities.Single().Actions.Single());
        Assert.Equal(ActionKind.RegistryCreateKey, action.Kind);
        Assert.Equal(RegistryHiveKind.LocalMachine, action.Hive);
        Assert.Equal(@"SOFTWARE\Evo\Y", action.KeyPath);
    }
    [Fact]
    public void AccionBcd_SeLeeDelCatalogoJson()
    {
        const string json = """
        {
          "metadata": { "version": "1.0.0", "schemaVersion": 1 },
          "capabilities": [
            {
              "id": "test.bcd",
              "name": "Prueba BCD",
              "description": "prueba",
              "sectionId": 9,
              "risk": "Safe",
              "securityImpact": "Neutral",
              "privilege": "Admin",
              "restore": "SessionUndo",
              "reversibility": "Reversible",
              "confirmation": "None",
              "state": "Implemented",
              "variants": ["Evo"],
              "supportedBuilds": [19045],
              "actions": [
                { "type": "bcd", "order": 1, "description": "bcd set", "element": "safeboot", "operation": "Set", "value": "minimal" }
              ]
            }
          ]
        }
        """;

        var document = new CatalogLoader().LoadFromText(json);
        var action = Assert.IsType<BcdAction>(document.Capabilities.Single().Actions.Single());
        Assert.Equal(ActionKind.Bcd, action.Kind);
        Assert.Equal("safeboot", action.Element);
        Assert.Equal(BcdOperation.Set, action.Operation);
        Assert.Equal("minimal", action.Value);
    }
    [Fact]
    public void Bcd_SinEntry_CargaConCurrent()
    {
        const string json = """
        {
          "metadata": { "version": "1.0.0", "schemaVersion": 1 },
          "capabilities": [
            {
              "id": "test.bcd.noentry",
              "name": "Prueba BCD sin entry",
              "description": "prueba",
              "sectionId": 9,
              "risk": "Safe",
              "securityImpact": "Neutral",
              "privilege": "Admin",
              "restore": "SessionUndo",
              "reversibility": "Reversible",
              "confirmation": "None",
              "state": "Implemented",
              "variants": ["Evo"],
              "supportedBuilds": [19045],
              "actions": [
                { "type": "bcd", "order": 1, "description": "bcd set", "element": "safeboot", "operation": "Set", "value": "minimal" }
              ]
            }
          ]
        }
        """;

        var document = new CatalogLoader().LoadFromText(json);
        var action = Assert.IsType<BcdAction>(document.Capabilities.Single().Actions.Single());
        Assert.Equal("{current}", action.Entry);
    }

    [Fact]
    public void Bcd_ConEntry_GlobalSettings_CargaConEsaEntrada()
    {
        const string json = """
        {
          "metadata": { "version": "1.0.0", "schemaVersion": 1 },
          "capabilities": [
            {
              "id": "test.bcd.entry",
              "name": "Prueba BCD con entry",
              "description": "prueba",
              "sectionId": 9,
              "risk": "Safe",
              "securityImpact": "Neutral",
              "privilege": "Admin",
              "restore": "SessionUndo",
              "reversibility": "Reversible",
              "confirmation": "None",
              "state": "Implemented",
              "variants": ["Evo"],
              "supportedBuilds": [19045],
              "actions": [
                { "type": "bcd", "order": 1, "description": "bcd set", "entry": "{globalsettings}", "element": "highestmode", "operation": "Set", "value": "true" }
              ]
            }
          ]
        }
        """;

        var document = new CatalogLoader().LoadFromText(json);
        var action = Assert.IsType<BcdAction>(document.Capabilities.Single().Actions.Single());
        Assert.Equal("{globalsettings}", action.Entry);
        Assert.Equal("highestmode", action.Element);
        Assert.Equal("true", action.Value);
    }




    // ---------------------------------------------------------------- ayuda
    private static RegistryCreateKeyAction CreateKey(string keyPath) => new()
    {
        Order = 1,
        Description = "crear",
        Hive = RegistryHiveKind.LocalMachine,
        KeyPath = keyPath,
    };

    private static IReadOnlyList<CapabilityDefinition> Single(CapabilityAction action) =>
    [
        new CapabilityDefinition
        {
            Id = "test.wave4.capability",
            Name = "Prueba",
            Description = "prueba",
            SectionId = 9,
            Risk = RiskLevel.Safe,
            SecurityImpact = SecurityImpact.Neutral,
            Privilege = PrivilegeLevel.Admin,
            Restore = RestoreLevel.SessionUndo,
            Reversibility = Reversibility.Reversible,
            Confirmation = ConfirmationType.None,
            State = CapabilityState.Implemented,
            Variants = [Variant.Evo],
            SupportedBuilds = [19045],
            Actions = [action],
        },
    ];

    private static CapabilityCatalog CatalogOf(IEnumerable<CapabilityDefinition> definitions) =>
        new(new CatalogMetadata { Version = "1.0.0", SchemaVersion = 1 }, definitions);

    private static CapabilityCatalog CatalogOf(CapabilityDefinition definition) =>
        CatalogOf([definition]);

    private static ValidationReport Validate(IReadOnlyList<CapabilityDefinition> definitions) =>
        new CatalogValidator(KnownBuilds).Validate(CatalogOf(definitions));

    private static RegistryDeleteKeyAction DeleteKey(string keyPath) => new()
    {
        Order = 1,
        Description = "borrar",
        Hive = RegistryHiveKind.LocalMachine,
        KeyPath = keyPath,
    };

    private static TaskCreateAction NewTask() => new()
    {
        Order = 1,
        Description = "crear",
        TaskPath = @"\",
        TaskName = "AutoRegBackup",
        Execute = "schtasks",
        Arguments = "/run /i /tn \"\\Microsoft\\Windows\\Registry\\RegIdleBackup\"",
        Trigger = "Daily",
        TriggerAt = "00:30",
        UserId = "System",
        RunLevel = "Highest",
    };
}
