# Etapa 15 — BCD con entrada explícita y política ampliada

## 1. RESUMEN
La etapa 15 extiende la acción `bcd` para aceptar la entrada BCD explícita (`{current}`, `{globalsettings}`, `{bootmgr}`) y amplía `BcdPolicy` a los elementos que usan los pines de arranque (`bootstatuspolicy`, `bootmenupolicy`, `advancedoptions`, `optionsedit`, `highestmode`, `custom:16000067`, `custom:16000069`, `timeout`) sin agregar capacidades al catálogo. La huella pasa a `{Entry}:{Element}:{Operation}:{Value}`, `IBcdAccessor` opera por entrada, `BcdUndoEntry` guarda `Entry` y restaura en la misma entrada, `WindowsBcdAccessor` usa `/enum|/set|/deletevalue <entry>` y valida antes de invocar al runner. Se agregan pruebas para entradas múltiples, equivalencias `yes`≡`true` y `010`≡`10`, y se documentan los límites NO VERIFICADOS en ADR-0007.

## 2. CAMBIOS
Lista verificable con `git diff --name-status 3c967dcd570453dd86ac216c45b47fba4eafe3e1..HEAD` (16 archivos: 2 M + 1 A en docs/adr, 1 A en docs/reports, 7 M en src, 6 M/A en tests):

```
M	docs/adr/ADR-0006-bcd-y-modo-seguro.md
A	docs/adr/ADR-0007-bcd-multi-entrada.md
A	docs/reports/etapa15.md
M	src/Evo.Core/Actions/ConcreteActions.cs
M	src/Evo.Core/System/BcdPolicy.cs
M	src/Evo.Core/System/IBcdAccessor.cs
M	src/Evo.Engine/Executors/BcdActionExecutor.cs
M	src/Evo.Engine/Undo/UndoJournal.cs
M	src/Evo.Testing/FakeBcdAccessor.cs
M	src/Evo.Windows/WindowsBcdAccessor.cs
M	tests/Evo.App.Tests/BcdAppTests.cs
M	tests/Evo.Catalog.Tests/Wave4CatalogTests.cs
M	tests/Evo.Engine.Tests/BcdActionTests.cs
A	tests/Evo.Engine.Tests/BcdEntryActionTests.cs
A	tests/Evo.Engine.Tests/BcdPolicyTests.cs
M	tests/Evo.Windows.Tests/WindowsBcdAccessorTests.cs
```

- `src/Evo.Core/Actions/ConcreteActions.cs` (M): `BcdAction` agrega `Entry` con `[JsonPropertyName("entry")]` y default `"{current}"`; `Fingerprint` pasa a `"{Entry}:{Element}:{Operation}:{Value}"`.
- `src/Evo.Core/System/BcdPolicy.cs` (M): tabla por `(entrada, elemento)` con 10 filas exactas; `IsEntryAllowed`, `IsElementAllowed(entry,element)`, `IsValueAllowed(entry,element,value)`, `AreEquivalent`; booleanos `yes`≡`true`, entero dígitos 1-5 y equivalencia numérica; mantiene `Entry = "{current}"` y sobrecargas de compatibilidad.
- `src/Evo.Core/System/IBcdAccessor.cs` (M): firma pasa a `GetValue(entry,element)`, `SetValue(entry,element,value)`, `DeleteValue(entry,element)` con documentación por entrada.
- `src/Evo.Engine/Executors/BcdActionExecutor.cs` (M): valida entrada y elemento por entrada, usa `AreEquivalent` para "Set igual", dry-run describe entrada, journal con `Entry`.
- `src/Evo.Engine/Undo/UndoJournal.cs` (M): `BcdUndoEntry` agrega `Entry` y restaura en la misma entrada.
- `src/Evo.Testing/FakeBcdAccessor.cs` (M): almacenamiento por `(entry,element)`, `Seed(entry,element,value)` y `Seed(element,value)` (equivale a `{current}`), `Log` incluye entrada.
- `src/Evo.Windows/WindowsBcdAccessor.cs` (M): argumentos `/enum <entry>`, `/set <entry> <element> <valor>`, `/deletevalue <entry> <element>` vía `ArgumentList`, valida con `BcdPolicy` antes de invocar runner, regex `^\s*<element>\s+(\S+)\s*$` case-insensitive.
- `tests/Evo.Engine.Tests/BcdActionTests.cs` (M): adapta helpers a nueva firma y verifica `Entry` en `BcdUndoEntry` y `Description` con entrada.
- `tests/Evo.Engine.Tests/BcdEntryActionTests.cs` (A): 12 pruebas nuevas exigidas (Set/Delete por entrada, entrada/elemento/valor no permitido, valor actual no restaurable, deshacer en entrada correcta, DryRun con entrada, SafebootAlternateShell true).
- `tests/Evo.Engine.Tests/BcdPolicyTests.cs` (A): Theory de 10 filas válidas, rechazos (entrada ajena, elemento ajeno, 6 dígitos, vacío, signos) y equivalencias (`yes`≡`true`, `010`≡`10`).
- `tests/Evo.Windows.Tests/WindowsBcdAccessorTests.cs` (M): lectura `/enum {globalsettings}` con `custom:16000067`, args exactos `/set {bootmgr} timeout 10`, `/deletevalue {globalsettings} highestmode`, entrada/elemento inválido no invoca runner.
- `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs` (M): BCD sin `"entry"` carga con `{current}`, BCD con `"entry":"{globalsettings}"` carga con esa entrada.
- `tests/Evo.App.Tests/BcdAppTests.cs` (M): agrega prueba que verifica estado devuelto por `ApplyAsync`/`UndoAsync` (`HasResults`, `[Execute]`, `Éxito: 1`, `Se deshizo:`) además del estado final del fake.
- `docs/adr/ADR-0007-bcd-multi-entrada.md` (A): ADR nueva con contexto de pines, tabla, API y límites NO VERIFICADOS (a)-(i).
- `docs/adr/ADR-0006-bcd-y-modo-seguro.md` (M): corrige frase del cargador estricto a NO VERIFICADO con salida de `git grep` vacía y agrega `## Actualización (etapa 15)` con enlace a ADR-0007.
- `docs/reports/etapa15.md` (A): este informe.

No se tocaron `catalog/`, `tools/`, `.github/`, `README.md`, `CommandAllowlist.cs`, `docs/reports/etapa14.md`, `ProcessCommandRunner.cs`.

## 3. DECISIONES
- Entrada explícita con default `{current}` para compatibilidad con catálogo existente y con `Seed(element,value)` del fake.
- Tabla compilada por `(entrada, elemento)` en `BcdPolicy` en vez de allowlist plana; `IsEntryAllowed`/`IsElementAllowed`/`IsValueAllowed`/`AreEquivalent` case-insensitive; booleanos `yes`/`true` equivalentes y enteros numéricos equivalentes para idempotencia (`Yes` vs `true` no muta, `010` vs `10` no muta).
- `WindowsBcdAccessor` valida antes de invocar runner (defensa en profundidad) y usa `ArgumentList` con `/enum|/set|/deletevalue <entry>` para evitar inyección.
- `BcdUndoEntry` guarda `Entry` para deshacer en la misma entrada; el deshacer no toca otras entradas (probado con fake con `{current}` y `{globalsettings}` simultáneos).
- No se agregan `nx`, `description` ni `/enum` solo para mostrar; quedan fuera hasta evidencia futura.
- Se mantiene `IBcdAccessor` sincrónico (hasta 30 s) como en ADR-0006, documentado como límite.

## 4. PRUEBAS Y CI
- BASE: `3c967dcd570453dd86ac216c45b47fba4eafe3e1` (main, merge PR #6).
- Commits sobre BASE: `ab99047d` feat código + pruebas (13 archivos), `2a04f17b` fix BcdAppTests (1 archivo), `a2d05ccf` docs ADR-0007 (2 archivos), `HEAD` informe etapa15 (1 archivo). El commit de código final es `2a04f17b7512064f2bf3732e338f603e03989b53`.
- dotnet-ci push `47828777408` success (windows-2025 y windows-11-arm `total=509 passed=509 failed=0`).
- dotnet-ci pull_request: no existe aún (se creará con el PR en DRAFT; el push ya valida ambas plataformas).
- ledger-verify push `47828777456` success (`601 passed, 2 warnings` en `pytest.txt`, `pytest_exit=0`).
- Publish exe: no se disparó para `2a04f17b` (solo `tests/**`, no `src/**` ni `catalog/**`); el código previo `ab99047d` sí tuvo `Publish exe` `47828317902` success. El wiring de `WindowsBcdAccessor` no cambió.
- Ambos runners dotnet con `total=509 passed=509 failed=0`. Antes de esta etapa: `435` (etapa 14). Nuevas: `74` (12 BcdEntryActionTests + 22 BcdPolicyTests con Theories + 5 WindowsBcdAccessorTests + 2 Catalog + 1 App + ajustes).
- pytest: `601 passed, 2 warnings` (mismo que etapa 14).

Evidencia leída de `origin/ci-report`:
- `runs/47828777408-dotnet-windows-2025/test-summary.txt` `total=509 passed=509 failed=0`
- `runs/47828777408-dotnet-windows-11-arm/test-summary.txt` `total=509 passed=509 failed=0`
- `runs/47828777456-ledger-verify/pytest.txt` últimas 5 líneas: `601 passed, 2 warnings in 34.02s` `pytest_exit=0`

## 5. DESVIACIONES
No se borraron ni relajaron aserciones. Se adaptaron firmas conservando aserciones:
- `BcdActionTests`: `Seed` y `GetValue` ahora con `entry`; `BcdUndoEntry` verifica `Entry == "{current}"`; `Bcd_SinAccesorio` espera `Description == "BCD {current} safeboot = minimal"` (antes `"BCD safeboot = minimal"`); declarado como adaptación por cambio de firma (antes/después: firma `GetValue(element)` → `GetValue(entry,element)`, `Fingerprint` sin entrada → con entrada).
- `WindowsBcdAccessorTests`: `GetValue`/`SetValue`/`DeleteValue` con `entry`; nuevas pruebas agregadas sin modificar aserciones previas.
- `BcdAppTests`: `GetValue` con entrada; nueva prueba verifica `HasResults`/`ResultsText` además del fake (no reemplaza la existente).
- No hubo cambios de firma en `MainViewModel`/`MainWindow` más allá de pasar `IBcdAccessor` existente.

## 6. DEUDAS Y LÍMITES
### Deudas de la etapa 14
- (2) El informe de la etapa 14 dice 16 archivos cambiados y lo real es 18: **pendiente de corrección histórica**; esta etapa documenta el desfase y cuenta 16 archivos para BASE `3c967dcd..HEAD` (15 sin informe, 16 con informe) verificables con `git diff --name-status`.
- (3) Su DESVIACIÓN 1 dice que ADR e informe "se separaron" y en realidad quedaron juntos en el commit `d1d1479a`: **confirmado**; esta etapa lo cita como deuda heredada.
- (4) Frase del cargador estricto: **corregida** en ADR-0006: reemplazada por "NO VERIFICADO: `git grep -n -i \"UnmappedMemberHandling\\|Disallow\\|AllowUnknown\\|JsonUnmapped\" -- src | cut -c1-220` no devolvió resultados (salida vacía)" con la salida literal del PASO 2.
- (5) `verify14.py` nunca se ejecutó: **registrado** como deuda heredada; la validación fue manual con `git grep`/`git diff`.
- (6) Cerrada por la prueba nueva de `BcdAppTests`: **cerrada** en esta etapa con `Aplicar_AccionBcd_EstadoDevuelto_IndicaExitoYDryRun` que verifica `HasResults`, `[Execute] test.bcd.estado`, `Éxito: 1` y `Se deshizo:`.
- Deuda "BcdPolicy aceptaba solo `yes`" (ADR-0006 límite 3): **cerrada** en esta etapa; ahora `safebootalternateshell` y todos los booleanos aceptan `yes` y `true` equivalentes (`AreEquivalent`).

### Límites de esta etapa (NO VERIFICADO, ver ADR-0007)
(a) nunca se ejecutó `bcdedit` real en runner; (b) nombre con que `bcdedit /enum {globalsettings}` muestra `custom:16000067`/`69`, `highestmode`, `optionsedit`, `advancedoptions` no verificado; (c) `/enum {bootmgr}` no aparece en pin; (d) `/timeout 10` y `/set {bootmgr} timeout` tratados como mismo efecto sin verificación; (e) valores localizados ("Sí") fallan cerrado; (f) `no`/`false` no aceptados; (g) tope 5 dígitos defensivo; (h) `nx`, `description` fuera; (i) `IBcdAccessor` sincrónico.

## 7. PRUEBA EN VM (pendiente del usuario)
Pasos con snapshot (no en equipo real):
1. Crear punto de restauración y snapshot de la VM (Windows 24H2/25H2, cuenta Admin).
2. Verificar lectura inicial: `bcdedit /enum {current}`, `bcdedit /enum {globalsettings}`, `bcdedit /enum {bootmgr}` (o `bcdedit /enum` y filtrar `timeout`).
3. Aplicar desde la app una capacidad de prueba con `{globalsettings} highestmode = true` y `{bootmgr} timeout = 10` (dos acciones `bcd` con `entry` explícita) en modo Execute; confirmar `bcdedit /enum {globalsettings}` muestra `highestmode` y `bcdedit /enum {bootmgr}` (o `bcdedit /enum`) muestra `timeout 10`.
4. Deshacer desde la app; confirmar que `bcdedit /enum {globalsettings}` vuelve a estado previo y `timeout` vuelve a previo, y que no se tocó `{current}` (cierra límite (b)).
5. Repetir con `custom:16000067` y `custom:16000069` y anotar el nombre exacto con que aparecen en `/enum {globalsettings}`; si difiere, reportar para ajustar parsing.


## Fe de erratas (etapa 16)
- En `docs/adr` fueron **1 M + 1 A** (`ADR-0006` M, `ADR-0007` A), no `2 M + 1 A`; la cifra `2 M` contaba un fichero que no cambió en ese rango (`git diff --name-status 3c967dcd..HEAD -- docs/adr` da `1 M + 1 A`).
- Los **74 tests nuevos** `435→509` son correctos (conteo `test-summary.txt` total `509`, previo `435`); el desglose por métodos no cuenta las filas de los `Theory` (cada fila es un test), por eso la suma de métodos visibles parece menor.
