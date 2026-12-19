# Etapa 14 — BCD {current} para modo seguro y limpieza de MainViewModel

## 1. RESUMEN
En la etapa 14 el motor gana la acción `bcd` (BCD `{current}`) para el modo seguro, con una allowlist cerrada (`safeboot` → `minimal`/`network`, `safebootalternateshell` → `yes`), ejecutor con lectura previa, validación de restaurabilidad, idempotencia, `DryRun`/`Audit` sin mutar y diario `BcdUndoEntry` que revierte `PreviousValue`. `WindowsBcdAccessor` ejecuta `bcdedit` real con argumentos exactos, timeout de 30 s y salida truncada a 32 KB. `MainViewModel` cablea `IBcdAccessor` en `ActionContext` y `UndoContext`, y extrae `PrepareExecution` para eliminar la duplicación de ~45 líneas entre `SimulateAsync` y `ApplyAsync` dejada en la etapa 13. El catálogo no cambia: `repair.safe-mode` sigue `Specified` porque la capacidad completa requiere además Winlogon/Shell y `SafeMode.json`, fuera del alcance de esta etapa.

## 2. CAMBIOS POR ARCHIVO
- `docs/adr/ADR-0006-bcd-y-modo-seguro.md` (A): ADR nueva; cabecera `Sustituye` corregida en `6bc3d0f9` para decir que resuelve solo la parte BCD y que la nota "NO EXPRESABLE" sigue vigente para Winlogon Shell y SafeMode.json; se agregó sección `## Límites declarados` con 8 puntos (CbsRetry, Winlogon Shell/SafeMode.json, BcdPolicy solo "yes" vs "yes|true" del pin, NO VERIFICADO traducción, sincrónico sin cancelación hasta 30 s, ResolveSystemExecutable duplicado, explorer.exe para otra etapa, ninguna capacidad usa bcd).
- `docs/reports/etapa14.md` (A): este informe (corregido).
- `src/Evo.App/MainViewModel.cs` (M, `3dbfd466` + `cf98b96d`): agrega `_bcd` y parámetro `bcd` opcional en constructor privado, `Create` y `CreateForTest`; registra `BcdActionExecutor` (9 ejecutores); pasa `Bcd = _bcd` en `ActionContext` y `bcd: _bcd` en `UndoContext`; extrae `PrepareExecution(capability, mode)` + `PreparedExecution` record.
- `src/Evo.App/MainWindow.xaml.cs` (M, `cf98b96d`): pasa `new WindowsBcdAccessor()` a `MainViewModel.Create`.
- `src/Evo.Core/Actions/CapabilityAction.cs` (M, `fe506a60`): agrega `Bcd = 8` a `ActionKind` y `JsonDerivedType(typeof(BcdAction), "bcd")`.
- `src/Evo.Core/Actions/ConcreteActions.cs` (M, `fe506a60`): agrega `BcdOperation { Set, Delete }` y `BcdAction { required Element, required Operation, Value, Fingerprint }`.
- `src/Evo.Core/System/BcdPolicy.cs` (A, `fe506a60`): tabla con `Entry = "{current}"` y `Allowed = { safeboot → minimal|network, safebootalternateshell → yes }`.
- `src/Evo.Core/System/IBcdAccessor.cs` (A, `fe506a60`): interfaz `GetValue`/`SetValue`/`DeleteValue` para `{current}`.
- `src/Evo.Engine/Executors/BcdActionExecutor.cs` (A, `fe506a60`, corregido en `b67f15f2`): 8 pasos; el fallo sin accesorio pasa la descripción como 4º argumento `Fail(..., null, Describe)`; lectura incluso en `DryRun`, bloqueo de valor actual no restaurable, idempotencia, `DryRun` `would-set`/`would-delete`, mutación en `try/catch`, apunte `BcdUndoEntry`.
- `src/Evo.Engine/Executors/IActionExecutor.cs` (M, `fe506a60`): agrega `IBcdAccessor? Bcd` a `ActionContext`.
- `src/Evo.Engine/Undo/IUndoContext.cs` (M, `fe506a60`): agrega `IBcdAccessor? Bcd => null` y `bcd` opcional en `UndoContext`.
- `src/Evo.Engine/Undo/UndoJournal.cs` (M, `fe506a60`): agrega `BcdUndoEntry` con `DryRun → NotReversible`, `Bcd null → Failed`, `PreviousValue null → DeleteValue` sino `SetValue`.
- `src/Evo.Testing/FakeBcdAccessor.cs` (A, `fe506a60`): fake con `Seed(element, value)`, `MutationCount`, `Log`, `ThrowOnSet`.
- `src/Evo.Windows/WindowsBcdAccessor.cs` (A, `63e5581f`, tocado en `cf98b96d` con 1 línea): `bcdedit.exe` en `System32`/`Sysnative`, comandos `/enum`, `/set`, `/deletevalue` con `Entry`, parseo regex, error si código ≠ 0, timeout 30 s con `Kill(entireProcessTree: true)`, límite 32 KB, inyectable con `Func<IReadOnlyList<string>, BcdProcessResult>`.
- `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs` (M, `fe506a60`): agrega `AccionBcd_SeLeeDelCatalogoJson` que verifica `type: bcd` → `BcdAction` con `Kind`/`Element`/`Operation`/`Value`.
- `tests/Evo.Engine.Tests/BcdActionTests.cs` (A, `fe506a60`, corregido en `b67f15f2`): 10 pruebas: `Bcd_Set_ValorAusente_LoCreaYDeshacerLoElimina`, `Bcd_Set_ValorDistinto_LoCambiaYDeshacerRestauraElPrevio`, `Bcd_Set_MismoValor_NoMutaYNoApuntaEnElDiario`, `Bcd_Delete_ValorPresente_LoEliminaYDeshacerLoRepone`, `Bcd_Delete_ValorAusente_NoMutaYNoApuntaEnElDiario`, `Bcd_DryRun_NoMutaNiApuntaEnElDiario`, `Bcd_ElementoOValorNoPermitido_FallaSinMutar`, `Bcd_ValorActualNoRestaurable_FallaSinMutar`, `Bcd_FalloAlEscribir_NoApuntaEnElDiario`, `Bcd_SinAccesorio_FallaSinMutar` (con `Assert.Null(PreviousState)` y `Assert.Equal("BCD safeboot = minimal", Description)` agregados).
- `tests/Evo.Windows.Tests/WindowsBcdAccessorTests.cs` (A, `63e5581f`): 6 pruebas: `Leer_ValorPresente_DevuelveElValor`, `Leer_ValorAusente_DevuelveNulo`, `Escribir_UsaLosArgumentosExactos`, `Borrar_UsaLosArgumentosExactos`, `CodigoDeSalidaDistintoDeCero_Lanza`, `ElementoNoPermitido_NoEjecutaNada`.
- `tests/Evo.App.Tests/BcdAppTests.cs` (A, `51f26f03`): 1 prueba `Aplicar_AccionBcd_ConFake_MutaYDeshaceHastaElEstadoOriginal`: capacidad `test.bcd` Implemented/Risk Safe/Confirmation None/Restore SessionUndo con `BcdAction safeboot Set minimal`, `FakeBcdAccessor.Seed("safeboot","network")`, `CreateForTest` con fakes, `ApplyAsync` verifica `minimal` y `MutationCount == 1`, `UndoAsync` verifica `network`.

Lista completa verificable con `git diff --name-status BASE..HEAD` (16 archivos: 4 A docs/reports+adr, 6 M src, 2 A src, 4 tests).

## 3. EVIDENCIA DE CI
- BASE: `7a52efc3898474a7b5467b99885a5d1d1be249c2` (main, merge PR #5).
- Commits sobre BASE (`git log BASE..HEAD`): `3dbfd466` refactor `PrepareExecution`, `fe506a60` BCD núcleo+motor, `63e5581f` `WindowsBcdAccessor`, `cf98b96d` wiring App, `d1d1479a` ADR-0006 y reporte inicial, `6bc3d0f9` docs: límites de la acción BCD en la ADR-0006, `b67f15f2` fix: la descripción del fallo sin accesorio BCD va en su campo, `51f26f03` test: aplicar y deshacer una acción BCD desde la aplicación.
- Histórico del commit anterior `d1d1479a` (antes de esta corrección): `dotnet-ci` push `47740194798` success, `dotnet-ci` pull_request `47740202815` success, `ledger-verify` push `47740194795` success, `Publish exe` push `47740194941` success; ambos runners dotnet con `total=434 passed=434 failed=0`.
- Código final de esta entrega (PASO 4/5): `51f26f03` (`51f26f03353db843ff647020adff9238f409f640`):
  - `dotnet-ci` push `47811169945` success (windows-2025 y windows-11-arm `total=435 passed=435 failed=0`).
  - `dotnet-ci` pull_request `47811178387` success (windows-2025 y windows-11-arm `total=435 passed=435 failed=0`).
  - `ledger-verify` push `47811169861` success (`601 passed, 2 warnings` en `pytest.txt`, `pytest_exit=0`).
  - `Publish exe` push `47811169847` success.
  - Medidos desde `origin/ci-report`: `runs/47811169945-dotnet-windows-2025/test-summary.txt` `total=435 passed=435 failed=0`, `runs/47811169945-dotnet-windows-11-arm/test-summary.txt` `total=435 passed=435 failed=0`, `runs/47811178387-dotnet-windows-2025/test-summary.txt` `total=435 passed=435 failed=0`, `runs/47811178387-dotnet-windows-11-arm/test-summary.txt` `total=435 passed=435 failed=0`, `runs/47811169861-ledger-verify/pytest.txt` `601 passed`.

## 4. CIFRAS (antes/después)
| Métrica | Antes (7a52efc3) | Después (51f26f03) |
|---|---:|---:|
| Capacidades | 144 | 144 |
| Implemented | 94 | 94 |
| Specified | 50 | 50 |
| Acciones totales | 366 | 366 |
| ActionKind valores | 0-7 | 0-8 (+Bcd) |
| Ejecutores en MainViewModel | 8 | 9 (+BcdActionExecutor) |
| dotnet total (medido) | 417 (histórico 7a52efc3) / 434 (d1d1479a) | 435 |
| dotnet passed (medido) | 417 / 434 | 435 |
| dotnet failed | 0 | 0 |
| pytest (medido) | 601 (histórico) | 601 |
| rangos-build.md | 94/50 | 94/50 |

## 5. DESVIACIONES
1. La ADR y el primer informe quedaron en el mismo commit `d1d1479a`; se separaron después en `6bc3d0f9` con la sección `## Límites declarados`.
2. `verify14.py` no se ejecutó; la revisión fue manual con comandos directos (`git diff --name-status`, `git log`, `git grep` sobre `CatalogLoader.cs` y `ActionResult Fail`).
3. El test de la app faltaba en la entrega original y se agregó después en `51f26f03` (`tests/Evo.App.Tests/BcdAppTests.cs`), y el fallo sin accesorio tenía la descripción en el campo equivocado (`PreviousState` en vez de `Description`) corregido en `b67f15f2`.
4. Ninguna capacidad del catálogo usa todavía la acción `bcd`; la etapa solo agrega la acción al motor y al diario.
5. El lanzamiento de `explorer.exe` (`repair.explorer-restart`) no está cubierto por esta acción; queda para otra etapa.
6. La restauración de `Winlogon Shell` no está modelada; sigue fuera del motor.
7. La comprobación de `CbsRetry` que hace el pin (SafeMode.ps1 bloquea los modos que no son Exit si hay CbsRetry pendiente) no está modelada.
8. `WindowsBcdAccessor` es sincrónico y corre dentro de `Task.Run` en el coordinador; no atiende el `CancellationToken` y puede tardar hasta 30 s sin poder cancelarse.
9. La lista compilada acepta solo `safeboot` → `minimal`/`network` y `safebootalternateshell` → `yes`, mientras el pin al leer acepta `yes` y `true`; un valor distinto en el sistema falla cerrado como "valor actual no restaurable".
10. `ResolveSystemExecutable` está duplicado: copiado en `WindowsBcdAccessor` desde `ProcessCommandRunner` en vez de compartirse (deuda menor).
11. Refactor de `MainViewModel`: `PrepareExecution` extrae ~45 líneas duplicadas de `SimulateAsync`/`ApplyAsync` (commit `3dbfd466`).
12. El commit `cf98b96d` también tocó `src/Evo.Windows/WindowsBcdAccessor.cs` con una sola línea (eliminación de `using System.Text;` sin uso).

## 6. NO VERIFICADO
- `bcdedit` real no se ejecutó en ningún runner; todos los tests usan fakes o runner inyectado.
- El formato de la salida de `bcdedit /enum {current}` y la posible traducción de los valores al idioma de Windows (por ejemplo "Sí" en vez de "yes") no se verificó en Windows real; si ocurre, la acción falla cerrada por allowlist.
- El efecto de un punto de restauración sobre el BCD no se verificó; `RestorePoint` no se probó que reponga BCD.

## 7. PRUEBA EN VM (pendiente del usuario)
Ninguna capacidad del catálogo usa todavía la acción `bcd`, por lo que no hay nada que probar en VM todavía desde el catálogo. La primera prueba en VM llegará con la etapa de catálogo que use la acción (`repair.safe-mode` o similar). En ese momento se verificará en máquina virtual con snapshot que `bcdedit /enum {current}` cambia y que `Deshacer` vuelve al valor previo con el punto de restauración si corresponde. No se debe probar en equipo real.

