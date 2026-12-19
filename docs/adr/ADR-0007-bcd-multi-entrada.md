# ADR-0007 — BCD multi-entrada ({current}, {globalsettings}, {bootmgr})

- **Estado**: Aceptado (etapa 15)
- **Decide**: extender la acción `bcd` para aceptar la entrada BCD explícita y ampliar `BcdPolicy` a los elementos que usan los pines sin agregar capacidades al catálogo
- **Contexto de código**: `src/Evo.Core/Actions/ConcreteActions.cs` (`BcdAction.Entry`), `src/Evo.Core/System/BcdPolicy.cs` (tabla por (entrada, elemento)), `src/Evo.Core/System/IBcdAccessor.cs` (firma con `entry`), `src/Evo.Engine/Executors/BcdActionExecutor.cs`, `src/Evo.Engine/Undo/UndoJournal.cs` (`BcdUndoEntry.Entry`), `src/Evo.Windows/WindowsBcdAccessor.cs`, `src/Evo.Testing/FakeBcdAccessor.cs`
- **Sustituye**: amplía ADR-0006 (que solo permitía `{current}` con `safeboot`/`safebootalternateshell`); la nota 'NO EXPRESABLE' de `repair.safe-mode` sigue vigente para Winlogon/Shell y SafeMode.json

## Contexto

ADR-0006 limitó `BcdPolicy` a `{current}` con `safeboot` → `minimal|network` y `safebootalternateshell` → `yes` (evidencia `atlas@ec3c4058` `SafeMode.ps1` líneas 53-65 y 155-181). La revisión de los pines mostró que los toggles de arranque usan otras entradas y elementos no cubiertos:

- `atlas@ec3c4058` `package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1` (`/set {globalsettings} advancedoptions true` y `Remove-AtlasToggleBcdValue {globalsettings} advancedoptions`)
- `atlas@ec3c4058` `Toggles/Boot/AutomaticRepair.ps1` (`/set {current} bootstatuspolicy IgnoreAllFailures|DisplayAllFailures`)
- `atlas@ec3c4058` `Toggles/Boot/BootLogo.ps1` (`/set {globalsettings} custom:16000067 true` y borrado)
- `atlas@ec3c4058` `Toggles/Boot/HighestMode.ps1` (`/set {globalsettings} highestmode true` y borrado)
- `atlas@ec3c4058` `Toggles/Boot/KernelParameters.ps1` (`/set {globalsettings} optionsedit true` y borrado)
- `atlas@ec3c4058` `Toggles/Boot/NewBootMenu.ps1` (`/set {current} bootmenupolicy legacy|standard`)
- `atlas@ec3c4058` `Toggles/Boot/SpinningAnimations.ps1` (`/set {globalsettings} custom:16000069 true` y borrado)
- `atlas@ec3c4058` `package/Executables/AtlasModules/Scripts/Tweaks/qol/bcdedit-tweaks.psd1:6-8` (`/timeout 10` y `/set bootmenupolicy legacy`)
- `atlas@ec3c4058` `Atlas.InstallState.psm1:1462` (`bcdedit /enum {globalsettings}`)
- `winutil@70c23c80` `tools/autounattend.xml:527` (`bcdedit /set {bootmgr} timeout 0`)
- `winutil@70c23c80` `config/feature.json:103` (`bcdedit /set bootmenupolicy legacy`) y `:114` (`bcdedit /set bootmenupolicy standard`)

La acción `bcd` debía ganar la entrada explícita y la política debía ampliarse sin tocar el catálogo (etapa 15).

## Decisión

### 1. Acción `bcd` con `Entry`

- `BcdAction` gana la propiedad `Entry` (string, JSON `"entry"`). Valor por defecto `{current}` cuando el JSON no trae `"entry"`.
- Entradas permitidas (case-insensitive): `{current}`, `{globalsettings}`, `{bootmgr}`. Cualquier otra → la acción falla en validación sin tocar el sistema.
- Huella pasa a `{Entry}:{Element}:{Operation}:{Value}` (antes `{Element}:{Operation}:{Value}`).

### 2. `IBcdAccessor` por entrada

```csharp
string? GetValue(string entry, string element);
void SetValue(string entry, string element, string value);
void DeleteValue(string entry, string element);
```

- `BcdActionExecutor`, `BcdUndoEntry` (guarda `Entry`, `Element`, `PreviousValue` y restaura en la misma entrada), `UndoContext`, `FakeBcdAccessor` y `WindowsBcdAccessor` se actualizan a la nueva firma.
- `FakeBcdAccessor` conserva `Seed(element, value)` (equivale a `{current}`) y agrega `Seed(entry, element, value)`; `Log` incluye la entrada (`Get:{entry}:{element}`, `Set:{entry}:{element}=valor`, `Delete:{entry}:{element}`).
- Se mantiene `BcdPolicy.Entry = "{current}"` como constante pública de compatibilidad.

### 3. BcdPolicy por (entrada, elemento)

Tabla exacta (case-insensitive en entrada, elemento y valores; valores booleanos `yes`/`true` equivalentes):

| entrada | elemento | tipo | valores permitidos |
|---|---|---|---|
| `{current}` | `safeboot` | Enum | `minimal` \| `network` |
| `{current}` | `safebootalternateshell` | Booleano | `yes` \| `true` |
| `{current}` | `bootstatuspolicy` | Enum | `IgnoreAllFailures` \| `DisplayAllFailures` |
| `{current}` | `bootmenupolicy` | Enum | `legacy` \| `standard` |
| `{globalsettings}` | `advancedoptions` | Booleano | `yes` \| `true` |
| `{globalsettings}` | `optionsedit` | Booleano | `yes` \| `true` |
| `{globalsettings}` | `highestmode` | Booleano | `yes` \| `true` |
| `{globalsettings}` | `custom:16000067` | Booleano | `yes` \| `true` |
| `{globalsettings}` | `custom:16000069` | Booleano | `yes` \| `true` |
| `{bootmgr}` | `timeout` | Entero | solo dígitos, 1 a 5 dígitos (`0`..`99999`) |

- Booleano = `yes` y `true` equivalentes (cierra deuda de ADR-0006: antes `safebootalternateshell` solo aceptaba `yes` y el pin lee `yes|true`). No se aceptan `no`/`false`/`on`/`off`: si el valor actual es otro, falla cerrado como antes ("valor actual no restaurable").
- Entero: equivalentes si el número es igual (`010` ≡ `10`).
- API: `IsEntryAllowed(entry)`, `IsElementAllowed(entry, element)`, `IsValueAllowed(entry, element, value)`, `AreEquivalent(entry, element, a, b)`. Se mantiene `IsElementAllowed(element)` y `IsValueAllowed(element, value)` como sobrecargas que asumen `{current}` para compatibilidad.
- No se agregan `nx`, `description` ni ningún otro elemento.

### 4. Ejecutor

Mismas 8 reglas que en ADR-0006, ahora por entrada:

1. Valida entrada → fail si no permitida.
2. Valida elemento para esa entrada y valor para `Set` → fail si no permitido (`Delete` con `Value != null` → fail).
3. Sin accesorio → fail-closed sin mutar (mantiene `Describe` como 4º argumento).
4. Lee valor actual con `GetValue(entry, element)` también en `DryRun`.
5. Valor actual no restaurable (no está en allowlist) → fail sin mutar.
6. `Set` con valor actual equivalente (`AreEquivalent`) → Ok sin mutar ni journal; `Delete` con ausente → Ok sin mutar.
7. `!context.Mutates` (`DryRun`/`Audit`) → Ok con `NextState = "would-set {entry} {element}=value"` o `"would-delete {entry} {element}"` sin mutar.
8. Mutar en `try/catch` (`SetValue`/`DeleteValue` con entrada) → si lanza → fail; si éxito → apunta `BcdUndoEntry { Entry, Element, PreviousValue = current }` y devuelve `Ok` con `NextState = value` o `null`.

`ReadCurrentState` delega en `GetValue(entry, element)`.

### 5. WindowsBcdAccessor

- Argumentos reales (vía `ArgumentList`, nunca cadena única): `/enum <entry>`, `/set <entry> <element> <valor>`, `/deletevalue <entry> <element>`.
- Valida entrada/elemento/valor con `BcdPolicy` antes de invocar el runner (si no es válido, no se llama al runner).
- Regex de lectura: `^\s*<Regex.Escape(element)>\s+(\S+)\s*$` case-insensitive por línea (soporta `custom:16000067`).

## Consecuencias

- La acción `bcd` ya puede expresar los toggles de arranque de Atlas y el timeout de `bootmgr` sin usar `CommandAction` ni ampliar la superficie fuera de la tabla.
- `repair.safe-mode` sigue `Specified` (requiere Winlogon/Shell y `SafeMode.json`).
- Reversibilidad por entrada: el diario guarda `Entry` y restaura en la misma entrada.
- Fail-closed se mantiene en todos los bordes (entrada/elemento/valor no permitido, valor actual no restaurable, sin accesorio, excepción en Get/Set/Delete, salida no cero, timeout).

## Límites declarados / NO VERIFICADO

(a) Nunca se ejecutó `bcdedit` real en un runner; todos los tests usan fakes o runner inyectado.
(b) El nombre con que `bcdedit /enum {globalsettings}` muestra `custom:16000067`, `custom:16000069`, `highestmode`, `optionsedit` y `advancedoptions` NO está verificado; si se mostrara con otro nombre, la lectura daría "ausente" y un deshacer borraría un valor preexistente ⇒ exige prueba en VM antes de confiar en esas capacidades.
(c) `/enum {bootmgr}` no aparece en el pin (solo `/set {bootmgr} timeout` en `winutil`); la lectura de `timeout` con `/enum {bootmgr}` es inferida.
(d) `/timeout 10` (atlas `bcdedit-tweaks.psd1:6`) y `/set {bootmgr} timeout N` (winutil `autounattend.xml:527`) se tratan como el mismo efecto; equivalencia no verificada en ejecución.
(e) Los valores booleanos localizados (ej. "Sí") hacen fallar cerrado cuando el elemento ya existe ("valor actual no restaurable").
(f) `no`/`false` no se aceptan como booleanos; un valor `no` existente falla cerrado.
(g) El tope de 5 dígitos del timeout (`0`..`99999`) es defensivo, NO VERIFICADO (el pin usa `0` y `10`; el máximo real de `bcdedit` no se midió).
(h) `nx` (mitigations `Toggles/Security/Mitigations.ps1`), `description` (`Scripts/Install/Tasks/Set-OemInformation.ps1`) y `/enum` solo para mostrar (`Toggles/Boot/ViewCurrentValues.ps1`) quedan fuera de la tabla.
(i) `IBcdAccessor` sigue siendo sincrónico (hasta 30 s en `Task.Run` sin cancelación), como en ADR-0006.

## Referencias

- `atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f` `Toggles/Boot/*.ps1`, `Scripts/Tweaks/qol/bcdedit-tweaks.psd1`, `Atlas.InstallState.psm1:1462`
- `winutil@70c23c80641d7370532af2f619b2842658600842` `tools/autounattend.xml:527`, `config/feature.json:103,114`

## Fe de erratas (etapa 16)
- El apartado "Contexto de código" lista `src/Evo.Engine/Undo/IUndoContext.cs` / `UndoContext` como actualizado en esta etapa. En realidad `IUndoContext.Bcd` y `UndoContext(bcd:)` ya existían en `origin/main` (introducidos en `fe506a60 feat: acción BCD en el núcleo y el motor`); el `git diff origin/main..HEAD -- src/Evo.Engine/Undo/IUndoContext.cs` es vacío, por lo que no hubo cambio en ese fichero en la etapa 15. La corrección no afecta a `BcdActionExecutor` ni a `BcdUndoEntry`, que sí se actualizaron.
