# ADR-0006 — BCD {current} y modo seguro (safe-mode)

- **Estado**: Aceptado (etapa 14)
- **Decide**: cómo se expresa el modo seguro con `bcdedit` sin romper ADR-0003 (reversibilidad honesta) ni ADR-0005 (expresividad del motor)
- **Contexto de código**: `src/Evo.Core/Actions/CapabilityAction.cs` (`ActionKind.Bcd`), `src/Evo.Core/Actions/ConcreteActions.cs` (`BcdOperation`, `BcdAction`), `src/Evo.Core/System/IBcdAccessor.cs`, `src/Evo.Core/System/BcdPolicy.cs`, `src/Evo.Engine/Executors/BcdActionExecutor.cs`, `src/Evo.Engine/Undo/UndoJournal.cs` (`BcdUndoEntry`), `src/Evo.Windows/WindowsBcdAccessor.cs`, `src/Evo.Testing/FakeBcdAccessor.cs`, `src/Evo.App/MainViewModel.cs` (wiring), `src/Evo.App/MainWindow.xaml.cs` (wiring)
- **Sustituye**: Resuelve solo la parte BCD del hueco de expresividad del pin `atlas@ec3c4058` `SafeMode.ps1` líneas 53-65 (lectura `/enum {current}`) y 155-181 (escritura `/set` y `/deletevalue`); la nota 'NO EXPRESABLE' de `repair.safe-mode` sigue vigente para Winlogon Shell y SafeMode.json

## Contexto

Hasta la etapa 13 el motor no sabía tocar BCD. El catálogo declaraba `repair.safe-mode` como `Specified` con 0 acciones y una nota técnica que decía explícitamente que el motor no tenía una acción que leyera un valor, lo guardara y lo repusiera. El pin (`SafeMode.ps1` y `SafeMode.psd1`) hace exactamente eso: lee `bcdedit /enum {current}`, define funciones que leen y escriben `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\Shell` y crea un `SafeMode.json` en una carpeta de recuperación.

El alcance de esta etapa se limita a BCD. Winlogon/Shell y `SafeMode.json` siguen fuera del motor y se documentan como NO VERIFICADO.

La etapa 13 también dejó una deuda de limpieza en `MainViewModel`: `SimulateAsync` y `ApplyAsync` duplicaban ~45 líneas de preparación (plan, coordinador, diario, contexto). Esta etapa la cierra.

## Decisión

### 1. Una acción nueva con contrato cerrado: `bcd`

- **`bcd`** (`BcdAction`): `element` (string, requerido), `operation` (`Set` | `Delete`), `value` (string, requerido para `Set`, `null` para `Delete`), `order`, `description`. Discriminador JSON exactamente `bcd`. `ActionKind.Bcd = 8`.
- Sin `line`: la línea del pin va en la `provenance` de la capacidad, como en las oleadas 2 y 3.
- El contrato es serializable por `System.Text.Json` con `JsonPolymorphic`/`JsonDerivedType` y se lee con `CapabilityAction` polimórfica; NO VERIFICADO: `git grep -n -i "UnmappedMemberHandling\\|Disallow\\|AllowUnknown\\|JsonUnmapped" -- src | cut -c1-220` no devolvió resultados (salida vacía, sin líneas), por lo que no se puede confirmar que el cargador estricto ignore propiedades desconocidas.

### 2. Allowlist compilada (fail-closed)

`BcdPolicy` es una tabla estática con entrada fija `{current}` (const `Entry`). Sólo se permiten:

| element | valores permitidos |
|---|---|
| `safeboot` | `minimal`, `network` |
| `safebootalternateshell` | `yes` |

- `IsElementAllowed` y `IsValueAllowed` son case-insensitive y rechazan `null`/vacío.
- Todo lo que no está en la tabla se rechaza **antes** de tocar el sistema (validación en `BcdActionExecutor` y de nuevo en `WindowsBcdAccessor`; defensa en profundidad).
- Si el valor actual leído es no restaurable (no está en la allowlist), la acción falla sin mutar: no se promete un deshacer que no se puede cumplir.

### 3. Ejecutor: leer → validar restaurabilidad → decidir → mutar

`BcdActionExecutor` (8 pasos, `IActionExecutor` con `Kind = Bcd`):

1. Valida elemento y, para `Set`, valor contra `BcdPolicy` (fail si no permitido).
2. Sin accesorio (`context.Bcd is null`) → `Fail` con mensaje de fail-closed y sin mutar.
3. Lee el valor actual con `IBcdAccessor.GetValue(element)` **también en `DryRun`/`Audit`** (el valor actual no restaurable se detecta igual).
4. Si el valor actual no es `null` y no es restaurable → `Fail`.
5. Idempotencia: `Set` con valor actual igual (case-insensitive) → `Ok` sin mutar, sin entrada en el diario; `Delete` con ausente → `Ok` sin mutar.
6. Si `!context.Mutates` (`DryRun`/`Audit`) → `Ok` con `NextState = would-set …` o `would-delete …`, sin mutar.
7. Mutar dentro de `try/catch`: `SetValue` o `DeleteValue`; si lanza → `Fail` con `PreviousState = current`.
8. Éxito → apunta `BcdUndoEntry { Element, PreviousValue = current }` y devuelve `Ok` con `NextState = value` o `null` y `Mutated = true`.

`ReadCurrentState` delega en `IBcdAccessor.GetValue` y devuelve `null` si no hay accesorio o si lanza.

### 4. Diario: `BcdUndoEntry`

- `PreviousValue is null` → `DeleteValue(element)`; si no → `SetValue(element, PreviousValue)`.
- `DryRun` → `NotReversible`.
- Sin `Bcd` en `IUndoContext` → `Failed` con mensaje explícito.
- Excepción al restaurar → `Failed` con `FailureMessage = ex.Message`.

`IUndoContext` expone `IBcdAccessor? Bcd => null` por defecto; `UndoContext` lo recibe por constructor (`bcd` opcional, último parámetro).

### 5. Accesor real: `WindowsBcdAccessor`

- Ejecuta `bcdedit.exe` resuelto en `System32` (con `Sysnative` para proceso 32-bit en OS 64-bit); valida que la ruta no se escape del directorio.
- Comandos exactos: `bcdedit /enum {current}` para leer, `bcdedit /set {current} <element> <value>` para escribir, `bcdedit /deletevalue {current} <element>` para borrar.
- Lectura: parsea la salida línea a línea con regex case-insensitive `^\s*<element>\s+(\S+)\s*$`; si el proceso sale con código ≠ 0 → `InvalidOperationException`.
- Escritura/borrado: si código ≠ 0 → `InvalidOperationException` con salida incluida.
- Timeouts y límites: `WaitForExit(30_000)` y `Kill(entireProcessTree: true)` si excede; salida truncada a 32 KB.
- Inyectable para tests: constructor acepta `Func<IReadOnlyList<string>, BcdProcessResult>`; si no se inyecta, resuelve y ejecuta el binario real.
- Revalida `BcdPolicy` antes de ejecutar (defensa en profundidad).

### 6. Wiring en la app

- `MainViewModel` recibe `IBcdAccessor? bcd` opcional en `Create` y `CreateForTest`; lo guarda en `_bcd` y lo pasa a `ActionContext.Bcd` y a `UndoContext(bcd: _bcd)`.
- `MainWindow` crea `new WindowsBcdAccessor()` en producción y lo pasa a `MainViewModel.Create`.
- `BcdActionExecutor` se registra en el diccionario de ejecutores junto a los 8 existentes.

### 7. Limpieza de deuda de la etapa 13

`MainViewModel.PrepareExecution(capability, mode)` extrae las ~45 líneas duplicadas de `SimulateAsync`/`ApplyAsync` (validación de capacidad, `ToContract`, `PlannedStep`, `ExecutionPlan`, `EngineCoordinator`, `JournalFor`, `ActionContext`). Ambas ramas llaman al método privado y usan `PreparedExecution` record.

## Alternativas descartadas

| Alternativa | Por qué no |
|---|---|
| Reutilizar `CommandAction` con `bcdedit.exe` | Rompe la allowlist y la trazabilidad de `BcdPolicy`; el diario no sabría que es BCD y no podría restaurar `PreviousValue` sin parsear argumentos. |
| Permitir cualquier `element`/`value` de BCD | Amplía la superficie de mutación sin evidencia del pin; esta etapa solo cubre lo que el pin usa para modo seguro. |
| Guardar `PreviousValue` sin validar restaurabilidad | Promete un deshacer que puede fallar al restaurar un valor no permitido; se prefiere fallar antes de mutar. |
| No leer en `DryRun` | Oculta el caso de valor actual no restaurable hasta `Execute`; se lee siempre para fallar igual en simulación. |

## Consecuencias

- `repair.safe-mode` sigue `Specified` en esta etapa (el catálogo no cambia): BCD ya es expresable, pero la capacidad completa requiere además Winlogon/Shell y `SafeMode.json`, que siguen NO EXPRESABLES y NO VERIFICADOS.
- Reversibilidad honesta: `BcdAction` es `Reversible` con `Restore = SessionUndo`; el diario restaura `PreviousValue`; `ReadCurrentState` permite auditoría.
- Fail-closed en todos los bordes: sin accesorio, elemento/valor no permitido, valor actual no restaurable, `GetValue`/`SetValue`/`DeleteValue` que lanzan, salida de `bcdedit` con código ≠ 0, timeout, ruta que se escapa.
- NO VERIFICADO en este entorno (sin Windows): códigos de salida reales de `bcdedit`, formato exacto de `bcdedit /enum {current}` en 24H2/25H2, tiempos de ejecución, que el punto de restauración reponga BCD, y el comportamiento de `Winlogon\Shell` y `SafeMode.json`.
- Deuda cerrada: `PrepareExecution` elimina la duplicación de `SimulateAsync`/`ApplyAsync` dejada en la etapa 13.

## Límites declarados
1. No se modela la comprobación de CbsRetry que hace el pin (SafeMode.ps1 bloquea los modos que no son Exit si hay CbsRetry pendiente).
2. No se modela la restauración de Winlogon Shell ni SafeMode.json.
3. BcdPolicy acepta solo "yes" para safebootalternateshell; el pin al leer acepta "yes" y "true". Un valor distinto en el sistema falla cerrado ("valor actual no restaurable").
4. NO VERIFICADO: bcdedit podría mostrar los valores traducidos al idioma de Windows (por ejemplo "Sí"); si pasa, la acción falla cerrada. Sin prueba en Windows real.
5. IBcdAccessor es sincrónico y no atiende el token de cancelación: una llamada puede tardar hasta 30 s dentro de Task.Run sin poder cancelarse.
6. ResolveSystemExecutable está copiado en WindowsBcdAccessor desde ProcessCommandRunner en vez de compartirse (deuda menor).
7. El lanzamiento de explorer.exe (repair.explorer-restart) no está cubierto por esta acción; queda para otra etapa.
8. Ninguna capacidad del catálogo usa todavía la acción bcd.

## Actualización (etapa 15)

Etapa 15 amplía la acción `bcd` con la propiedad `Entry` (`{current}`, `{globalsettings}`, `{bootmgr}`) y la política por (entrada, elemento) descrita en [ADR-0007-bcd-multi-entrada.md](ADR-0007-bcd-multi-entrada.md). Ya no es solo `{current}`: la tabla ahora incluye `bootstatuspolicy`, `bootmenupolicy` (`{current}`), `advancedoptions`, `optionsedit`, `highestmode`, `custom:16000067`, `custom:16000069` (`{globalsettings}`) y `timeout` (`{bootmgr}`), con equivalencias `yes` ≡ `true` para booleanos y numérica para `timeout`. Ver ADR-0007 para evidencia de pines, tabla exacta y límites NO VERIFICADOS.

