# ADR-0008 — Acción shell (ShellRefresh y ExplorerRefresh)

- **Estado**: Aceptado (etapa 17)
- **Decide**: añadir la acción `shell` como acción cerrada con política fija (`ShellRefresh` y `ExplorerRefresh`), puerto `IShellAccessor`, fail-closed si falta el accesor, `DryRun` sin mutación y diario `NotReversible`
- **Contexto de código**: `src/Evo.Core/Actions/ConcreteActions.cs` (`ShellAction`, `ActionKind.Shell = 9`, `JsonPropertyName("operation")`), `src/Evo.Core/System/ShellPolicy.cs` (tabla `ShellRefresh → [ShellExperienceHost, explorer]` y `ExplorerRefresh → [explorer]`, `StopWait=5s`, `RecoveryWait=5s`, `RelaunchWait=15s`), `src/Evo.Core/System/IShellAccessor.cs` (`IsElevated`, `CurrentSessionId`, `StopProcess`, `WaitForShell`, `StartExplorer`), `src/Evo.Engine/Executors/ShellActionExecutor.cs` (`Kind=Shell`), `src/Evo.Windows/WindowsShellAccessor.cs` (Process.GetProcessesByName filtrado por SessionId + GetShellWindow/GetWindowThreadProcessId + Process.Start), `src/Evo.Testing/FakeShellAccessor.cs` (doble en memoria), `src/Evo.Catalog/CatalogValidator.cs` (regla `R-SHELL-OPERATION`), `src/Evo.App/MainViewModel.cs` / `MainWindow.xaml.cs` (wiring), `catalog/capabilities/section14_repair_diagnostic.json` (`repair.explorer-restart`) y `catalog/capabilities/section8_startup_shutdown.json` (`startup.user-shell.refresh`)
- **Sustituye**: resuelve la deuda de expresividad de `repair.explorer-restart` y `startup.user-shell.refresh` (Atlas `Invoke-AtlasUserShellRefresh.ps1` y WinUtil `Invoke-WinUtilExplorerUpdate.ps1:37-38`); las reglas `R-SHELL-OPERATION` y `R-BCD-POLICY` cierran la deuda de validador de las etapas 14-15

## Contexto

Hasta la etapa 16 el motor no sabía refrescar el shell. Dos capacidades del inventario quedaban como `Specified` con 0 acciones:

- `repair.explorer-restart` (sec14, `winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38` — `taskkill.exe /F /IM "explorer.exe"` y luego `Start-Process "explorer.exe"`, sin esperas ni límite de sesión)
- `startup.user-shell.refresh` (sec8, `atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1:19` — operación `ShellRefresh` en modo `-CurrentSession` para `ShellExperienceHost` y `explorer`)

El pin de Atlas (`Invoke-AtlasUserShellRefresh.ps1`) en modo `-CurrentSession` rechaza el token elevado, SYSTEM o TrustedInstaller con código de salida 11. WinUtil (`Invoke-WinUtilExplorerUpdate.ps1:37-38`) hace `taskkill.exe /F /IM "explorer.exe"` y luego `Start-Process "explorer.exe"` sin política adicional. La app EVO corre con `requireAdministrator` (manifiesto), por lo que el camino no-elevado no se ejercita desde la UI.

## Decisión

### 1. Acción `shell` cerrada (política fija)

- **`ShellAction`**: `operation` (string, requerido), `order`, `description`. Discriminador JSON `type = "shell"`, `JsonPropertyName("operation")` en minúsculas (desviación documentada: antes serializaba `Operation`).
- `ShellPolicy` es tabla estática (case-sensitive) con exactamente dos operaciones:

| operation | Processes | RestoreShell |
|---|---|---|
| `ShellRefresh` | `[ShellExperienceHost, explorer]` | `true` |
| `ExplorerRefresh` | `[explorer]` | `true` |

- `StopWait = 5s`, `RecoveryWait = 5s`, `RelaunchWait = 15s` (total bloqueante hasta ~25 s dentro de `Task.Run`).
- `Validate(operation)` y `TryGet(operation, out policy)` son la única allowlist; todo lo demás → fail-closed antes de tocar el sistema.

CatalogValidator aplica `R-SHELL-OPERATION`: si `type == shell` y `operation` no está en `ShellPolicy.Operations` → error `R-SHELL-OPERATION`. Junto a `R-BCD-POLICY` (etapa 15) cierra la deuda de validador dejada en 14-15.

### 2. Puerto `IShellAccessor`

```csharp
bool IsElevated { get; }
int CurrentSessionId { get; }
ShellStopOutcome StopProcess(string processName, int sessionId, TimeSpan waitForExit);
bool WaitForShell(int sessionId, TimeSpan timeout);
void StartExplorer(int sessionId);
```

- Implementación real `WindowsShellAccessor`: `IsElevated` usa `Environment.IsPrivilegedProcess` (sin try/catch; si no se puede determinar, IsPrivilegedProcess no lanza; nunca se asume no elevado por una excepción). `CurrentSessionId` usa `Process.GetCurrentProcess().SessionId`. `StopProcess` usa `Process.GetProcessesByName` filtrado por `SessionId` (`Kill` + `WaitForExit`). `WaitForShell` consulta `GetShellWindow` y `GetWindowThreadProcessId` de `user32` y exige un proceso `explorer` de esa sesión. `StartExplorer` usa `Process.Start` de `explorer.exe` de la carpeta de Windows, solo en la sesión propia (lanza `InvalidOperationException("EVO solo inicia explorer.exe en su propia sesión.")` si se pide otra; `Process.Start` hereda la sesión y el token del proceso de EVO).
- Doble `FakeShellAccessor`: `Running` por sesión, `Calls` (`Stop:proc:session`, `Wait:session:timeout`, `Start:session`), `AutoRelaunchExplorer` + `ExplorerStartsOnLaunch` + `StubbornProcesses` + `ThrowOnStop` para los tests de `ShellActionTests`.

### 3. Ejecutor `ShellActionExecutor`

1. Valida `operation` contra `ShellPolicy` → fail si no permitida.
2. Sin accesorio (`context.Shell is null`) → fail-closed sin mutar (mensaje `"El accesor del shell no está disponible"`).
3. `sessionId < 1` (no interactiva) → fail.
4. `!context.Mutates` (`DryRun`/`Audit`) → `Ok` con `NextState = "would-refresh {operation} en sesión {id}"`, sin mutar, sin diario.
5. Itera `policy.Processes` en `Task.Run`: `StopProcess(proc, sessionId, StopWait)`; `DidNotStop` → fail; `NotRunning` se tolera; excepción → fail.
6. Si `RestoreShell`: `WaitForShell(sessionId, RecoveryWait)`; si ya volvió → éxito; si no y `!IsElevated` → `StartExplorer(sessionId)` + `WaitForShell(RelaunchWait)`; si no y `IsElevated` → `WaitForShell(RelaunchWait)` sin `StartExplorer`.
7. Éxito → `ShellUndoEntry` con `NotReversible` (el refresco no se deshace) en `context.Journal`; `ReadCurrentState` devuelve `ShellRunning`/`ShellNotRunning` vía `WaitForShell(TimeSpan.Zero)`.

El mensaje `"Windows no relanzó el Explorador y EVO no lo inicia desde un proceso elevado"` es de EVO (no del pin de Atlas).

### 4. Catálogo (2 capacidades a Implemented)

- `repair.explorer-restart` (sec14, `Implemented`, `Admin`, `Low`, `shell:ExplorerRefresh` order 1) — `provenance: winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38. ledger_refs: winutil:feature:WPFToggleHideSettingsHome. Línea 470 inventario sección 14.` — `supportedBuilds [19045,22631,26100,26200]`
- `startup.user-shell.refresh` (sec8, `Implemented`, `User`, `Low`, `shell:ShellRefresh` order 1) — `provenance: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1:19. ledger_refs: atlas:script:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1. Línea 259 inventario sección 8. Origen Atlas Invoke-AtlasUserShellRefresh.ps1.` — `supportedBuilds [19045,22631,26100,26200]`

Ambas pasan de `Specified` con 0 acciones a `Implemented` con 1 acción `shell` cada una.

### 5. Wiring

- `MainViewModel` añade campo `_shell`, parámetro `IShellAccessor? shell` en `Create` y `CreateForTest`, lo guarda y lo pasa a `ActionContext.Shell` (diff `src/Evo.App/MainViewModel.cs`: `+ private readonly IShellAccessor? _shell;`, `+ IShellAccessor? shell = null`, `+ _shell = shell;`, `+ new ShellActionExecutor()`, `+ Shell = _shell`).
- `MainWindow` crea `new WindowsShellAccessor()` y lo pasa a `MainViewModel.Create` (diff `src/Evo.App/MainWindow.xaml.cs`).
- `CapabilityAction` suma `ActionKind.Shell = 9` y `JsonDerivedType(typeof(ShellAction), "shell")`.

## Límites

- El lanzamiento de `explorer.exe` desde un proceso **no elevado** no se ejercita desde la app porque el manifiesto es `requireAdministrator` (todo el camino `StartExplorer` solo se cubre con `FakeShellAccessor`; `WindowsShellAccessor` no se prueba contra procesos reales).
- La espera **bloquea hasta unos 25 s** (`StopWait 5s × N` + `RecoveryWait 5s` + `RelaunchWait 15s`) dentro de `Task.Run` con `CancellationToken`.
- **No verificado en VM**: ningún `repair.explorer-restart` / `startup.user-shell.refresh` se ha ejecutado contra `explorer.exe` real; solo fakes.
- Si se cancela la operación después de cerrar el Explorador y antes de relanzarlo, el shell depende de que Windows lo relance.
- Los tests de `WindowsShellAccessor` son solo seguros (`IsElevated == Environment.IsPrivilegedProcess`, `CurrentSessionId >=0`, `StopProcess` inexistente → `NotRunning`, `WaitForShell` no lanza, `StartExplorer` en sesión distinta lanza `InvalidOperationException`); el camino de lanzamiento real de `explorer.exe` no se ejercita.

## Desviación respecto del pin

- Atlas `Invoke-AtlasUserShellRefresh.ps1` en modo `-CurrentSession` **rechaza el token elevado, SYSTEM o TrustedInstaller con código 11** y nunca intenta relanzar.
- **EVO lo admite sin lanzar `explorer.exe`**: si `IsElevated` y Windows no relanzó solo tras `RecoveryWait`, EVO hace `WaitForShell(RelaunchWait)` sin `StartExplorer`; si sigue sin volver → fail con `"Windows no relanzó el Explorador y EVO no lo inicia desde un proceso elevado"`. El mensaje es de EVO y se testea en `ShellRefresh_Elevado_SinRelanzar_Falla` / `ExplorerRefresh_Elevado_SinRelanzar_Falla` (6 tests de catálogo real).

## Consecuencias

- Gana: `repair.explorer-restart` y `startup.user-shell.refresh` pasan a `Implemented` con 1 acción `shell` cada una (total catálogo `169 caps, 113 Implemented, 56 Specified, 386 acciones, 31 command, 2 shell`; antes `111/58/384/31/0`).
- Pruebas: `ShellPolicyTests` (5), `ShellActionTests` (17), `ShellRefreshCatalogTests` (6), `ShellAndBcdValidatorTests` (7) y `WindowsShellAccessorTests` (5) — 40 nuevos en origin/main..HEAD; `R-SHELL-OPERATION` + `R-BCD-POLICY` cierran deuda de validador.
- Riesgo: el `25 s` bloqueante debe vigilarse en UI (cancelación honesta); el camino elevado depende de que Windows relance `explorer` y sin VM no está verificado.
