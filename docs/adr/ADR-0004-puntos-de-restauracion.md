# ADR-0004 — Puntos de restauración del sistema

- **Estado**: Aceptado (etapa 11)
- **Decide**: cómo se crea el punto de restauración que el motor exige antes de
  mutar, sin que el motor conozca la implementación
- **Contexto de código**: `src/Evo.Core/Restore/IRestorePointService.cs`,
  `src/Evo.Core/Confirmation/IConfirmationProvider.cs`,
  `src/Evo.Engine/EngineCoordinator.cs` (puerta previa a la primera mutación),
  `src/Evo.Testing/FakeRestorePointService.cs`,
  `src/Evo.Testing/FakeConfirmationProvider.cs`
- **Sustituye**: la deuda declarada en el paso 8c («`EngineCoordinator` no
  referencia `RestoreLevel` y nadie crea el punto»)

## Contexto

Hasta el paso 8c el catálogo declaraba `Restore = RestorePoint` en 13
capacidades y `Confirmation = SummaryAndRestorePoint` en todas ellas, pero el
motor **no miraba ninguna de las dos cosas**: ejecutaba y punto. La deuda estaba
escrita en `docs/reports/paso8c.md`.

Al cerrarla aparecen dos decisiones distintas que conviene no mezclar:

1. **Quién pide confirmación** y con qué texto, según el riesgo.
2. **Quién crea el punto de restauración** en Windows y cuándo.

La segunda no se puede probar en este repositorio: los runners de CI son
`windows-2025` (edición Server, sin Protección del sistema) y `windows-11-arm`.
Los tests de `Evo.Engine` corren sobre fakes en memoria y **ningún test toca el
sistema**.

## Decisión

### 1. Todo por interfaces (REQ-004)

- `IRestorePointService.IsAvailableAsync()` dice si el sistema puede crear
  puntos. Devuelve `false` —no lanza— cuando la Protección del sistema está
  desactivada.
- `IRestorePointService.CreateAsync(descripción)` devuelve
  `RestorePointResult { Success, Id, ErrorMessage }`. Un resultado con
  `Success = true` **sin `Id`** se trata como fallo: sin identificador el punto
  no se puede enlazar al diario de deshacer.
- `IConfirmationProvider.ConfirmAsync(petición)` recibe el tipo de confirmación,
  el riesgo, el resumen de acciones y si el punto está disponible; devuelve
  `Approved`, `TypedText` y `Reason`.
- El motor recibe ambas por constructor (`EngineCoordinator(..., IRestorePointService?,
  IConfirmationProvider?)`). Si el contrato exige una y no está, **aborta**.

### 2. Orden de la puerta (sólo en `ExecutionMode.Execute`)

1. Se pide la confirmación que exige el contrato (nunca en `DryRun` ni en
   `Audit`). No se gasta un punto en algo que el usuario va a rechazar.
2. Si `Confirmation = TypeOperationName`, el texto escrito debe ser **exactamente**
   el id de la capacidad (`StringComparison.Ordinal`).
3. Si el contrato pide punto —`Restore >= RestorePoint` **o** confirmación
   `SummaryAndRestorePoint` / `TypeOperationName`—:
   - si no hay servicio configurado → aborta;
   - si `IsAvailableAsync` devuelve `false` o lanza → aborta (fail-closed);
   - si `CreateAsync` falla o no devuelve id → aborta (fail-closed);
   - si el usuario pasó `AcceptNoRestorePoint = true` en el contexto → ejecuta y
     el resumen lo declara (`RestorePointWaived = true`).
4. Sólo entonces se ejecuta la primera acción.

Un punto **por plan**, no por acción. El id se guarda en
`ExecutionSummary.RestorePointId` y en `UndoJournal.RestorePointId`, de modo que
las entradas de deshacer y el punto viajan juntos.

Todo aborto de esta puerta queda en `ExecutionSummary.AbortedReason`
(distinto de `BlockedReason`, que es del preflight) y deja `Results` vacío, con
lo que `Mutated` es `false` por construcción.

### 3. La implementación real queda pendiente y con nombre

Este ADR **no** implementa la llamada a Windows. Opciones, con lo que se sabe y
lo que no:

| Opción | Ventaja | Límite conocido | Estado |
| --- | --- | --- | --- |
| WMI `SystemRestore.CreateRestorePoint` (`root\default`, `SRClient`) | Es la API documentada de System Restore; devuelve número de secuencia, que sirve como `Id`. | Requiere que la Protección del sistema esté activa; no funciona en ediciones Server. | **NO VERIFICADO** en este pin ni en este sandbox |
| `Checkpoint-Computer -Description` (módulo `Microsoft.PowerShell.Management`) | Una línea, sin COM; devuelve el control al terminar. | Windows limita cuántos puntos se crean en una ventana de tiempo (frecuencia mínima configurable por `SystemRestorePointCreationFrequency`); el valor por defecto y el comportamiento exacto en 24H2/25H2 **NO VERIFICADO** aquí. | **NO VERIFICADO** |
| `srclient.dll` / COM directo | Control fino de tipo de punto. | Igual de dependiente de la Protección del sistema; más superficie que mantener. | Descartado para la primera versión |

Lo único verificado en el repositorio:

- `WinUtil` desactiva esa frecuencia mínima escribiendo
  `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\SystemRestore\SystemRestorePointCreationFrequency = 0`
  en `WPFTweaksRestorePoint` (`config/tweaks.json`, medido en
  `inventory/ledger/winutil-tweak-ops.tsv`). Es decir: **el límite de frecuencia
  existe** y una fuente del pin lo desactiva explícitamente antes de crear el
  punto. Eso confirma el límite, no su valor por defecto.
- `Atlas` describe su toggle `SystemRestore` como «activa la protección de la
  unidad de Windows, pero **no crea** un punto de restauración ni protege otras
  unidades» (`Toggles/General/SystemRestore.psd1`). Es decir: ni Atlas crea
  puntos; no hay código de referencia que copiar.
- `Atlas` sí **desactiva** System Restore por política
  (`DisableSR = 1`), así que en un sistema preparado por Atlas
  `IsAvailableAsync` debe devolver `false` y el motor debe abortar salvo
  `AcceptNoRestorePoint`. Esto es consecuencia de la política del pin, no una
  suposición.

### 4. Cómo se validará

- **En VM del responsable** (Windows 11 24H2/25H2 cliente, con Protección del
  sistema activada a mano): crear un punto, leer su número de secuencia,
  comprobar que aparece en `Get-ComputerRestorePoint`, y repetir con la
  Protección desactivada para verificar el camino fail-closed.
- **En CI no se valida**: `windows-2025` es Server y el runner ARM no es una
  máquina del usuario. Los tests de CI sólo cubren el motor con fakes.

## Consecuencias

- El motor ya **no** ejecuta una capacidad que exige punto sin tenerlo, salvo
  permiso explícito y registrado.
- Cualquier implementación futura debe encajar en `IRestorePointService`; si
  necesita más datos (tipo de punto, unidad), se amplía la interfaz, no el
  motor.
- `RestorePointWaived` es visible en el resumen: la aplicación puede avisar de
  que se ejecutó sin red de seguridad.
- Queda pendiente decidir si `AcceptNoRestorePoint` debe exigir su propia
  confirmación reforzada (hoy es una opción del contexto, no del diálogo).

## Evidencia de los pines

WinUtil declara el tweak `WPFTweaksRestorePoint` en `/tmp/upstream/winutil/config/tweaks.json:893` con contenido `WPFTweaksRestorePoint`. El valor aplicado de `SystemRestorePointCreationFrequency` es `0` y el valor de reversión es `1440`, registrado en `inventory/ledger/winutil-tweak-ops.tsv:142` (columnas applied/reverted `0` y `1440`, tipo `DWord`). La creación usa los cmdlets `Get-ComputerRestorePoint` (tweaks.json:910 `if (-not (Get-ComputerRestorePoint))`), `Enable-ComputerRestore` (tweaks.json:911 `Enable-ComputerRestore -Drive $Env:SystemDrive`) y `Checkpoint-Computer` con `-RestorePointType MODIFY_SETTINGS` (tweaks.json:914 `Checkpoint-Computer -Description \"System Restore Point created by WinUtil\" -RestorePointType MODIFY_SETTINGS`). WinUtil establece en `/tmp/upstream/winutil/functions/public/Invoke-WPFtweaksbutton.ps1:28` que el punto se toma antes de cualquier otro tweak (`# The restore point has to be taken before anything else changes` y `Step-WinUtilJob -Status \"Creating restore point\"`).

Atlas define el toggle `SystemRestore` en `/tmp/upstream/atlas/package/Executables/AtlasModules/Toggles/General/SystemRestore.psd1` con `SystemRestore.psd1:13` `@{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore'; Name = 'DisableSR'; Type = 'DWord'; Data = 1 }` para deshabilitar y `SystemRestore.psd1:23` `@{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore'; Name = 'DisableSR'; Operation = 'Delete' }` para habilitar. La implementación está en `/tmp/upstream/atlas/package/Executables/AtlasModules/Toggles/General/SystemRestore.ps1:12` con `Enable-ComputerRestore -Drive $windowsVolume -ErrorAction Stop` y la nota `System Protection is on for $windowsVolume. No restore point was created.` que indica que no crea un punto. Atlas también limpia puntos anteriores en `/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Install/Tasks/Invoke-DiskCleanup.ps1:173` con `vssadmin delete shadows \"/for=$SystemDrive\" /all /quiet` (`Invoke-DiskCleanup.ps1:173` `vssadmin.exe failed to delete system-volume restore points`), por lo que en un equipo con AtlasOS puede no haber puntos anteriores al instalar.

## Decisión de la etapa 11

1. Backend WMI con el paquete `System.Management` 8.0.0 (clase `SystemRestore`, espacio `root\default`). No se ejecuta `powershell.exe`. Se declara que la allowlist de comandos no cambia.
2. Tipo de punto `MODIFY_SETTINGS` (valor 12 de la API de Windows) y evento `BEGIN_SYSTEM_CHANGE` (100). Aclarar que el pin usa el nombre `MODIFY_SETTINGS` y que los números son de la API de Windows, no del pin.
3. Antes de crear, el servicio pone `SystemRestorePointCreationFrequency` en `0`, igual que el pin, y lo restaura en un bloque `finally` (si no existía, lo borra).
4. El servicio no habilita la Protección del sistema (el pin de WinUtil sí, con `Enable-ComputerRestore`). Si está apagada, `IsAvailable` es `false` y el motor aborta sin mutar.
5. `IsAvailable` es una verificación rápida: política `DisableSR` distinta de 1 y backend alcanzable. La autoridad real es crear y verificar: tras crear, el servicio consulta los puntos y exige uno nuevo (número de secuencia mayor que el máximo anterior y misma descripción). Si no aparece, `Fail` (fail-closed). Esto cubre el caso en que Windows devuelve éxito sin crear un punto por el límite de frecuencia.
6. El `Id` devuelto es el `SequenceNumber` como texto.
7. `AcceptNoRestorePoint` sigue sin estar expuesto en la UI. Exponerlo exige un ADR nuevo con `TypeOperationName`.

## Límites conocidos (NO VERIFICADO)

- Nombres y valores exactos de WMI: clase `SystemRestore` en `root\default`, método `CreateRestorePoint` con parámetros `Description`, `RestorePointType=12`, `EventType=100`; consulta `SELECT SequenceNumber, Description FROM SystemRestore`. Los valores 12 y 100 son de la API de Windows, documentados como `MODIFY_SETTINGS` y `BEGIN_SYSTEM_CHANGE`. No verificados en este repositorio ni en los runners de CI.
- Comportamiento ante límite de frecuencia: si `SystemRestorePointCreationFrequency` limita la creación, `CreateRestorePoint` puede devolver 0 (éxito) sin crear punto visible; se detecta por verificación posterior. Valores por defecto exactos en 24H2/25H2 no verificados aquí (el pin desactiva el límite poniéndolo en 0).
- Detección exacta de protección activa en `C:`: se infiere por política `DisableSR` y `IsReachable` del backend WMI; el estado real del proveedor `SystemRestore` por volumen no se consulta directamente. No verificado en Server 2025 ni en ARM.
- Tiempo de creación: la llamada WMI puede tardar decenas de segundos o minutos; se aplica timeout por defecto de 5 minutos y `CancellationToken`. No verificado en CI.
- Comportamiento en Windows 10 22H2: la API es la misma pero no se ha probado en VM 22H2; puede diferir en códigos de retorno o en disponibilidad de `SystemRestore`. Todo validado en la VM del usuario, no en CI (los runners son Server 2025 y Enterprise ARM).
- Todos los puntos anteriores quedan marcados como `NO VERIFICADO` hasta completar la validación en VM del responsable.

## Validación en VM

Pasos para el usuario con snapshot (Windows 11 24H2/25H2 y Windows 10 22H2, Protección del sistema activada):
1. Crear snapshot de VM limpia.
2. Abrir `SystemPropertiesProtection` y activar Protección del sistema en `C:` con uso de disco al menos 5%.
3. Ejecutar `Get-ComputerRestorePoint | Format-Table SequenceNumber, Description, CreationTime` y anotar el máximo `SequenceNumber`.
4. Abrir EVO CLEAN y aplicar una capacidad `High` (por ejemplo `privacy.*` con `Restore=RestorePoint`): debe crear punto y mostrar `Punto de restauración: <id>` en `ResultsText`.
5. Ejecutar de nuevo `Get-ComputerRestorePoint` y verificar que aparece uno nuevo con `SequenceNumber` mayor y `Description` igual a `EVO CLEAN — <capability.Id>`.
6. Restaurar snapshot, desactivar Protección del sistema en `C:` (o establecer política `DisableSR=1`), reiniciar si se requiere.
7. Aplicar la misma capacidad: la app debe mostrar `Requiere punto de restauración y la Protección del sistema no está disponible (<capability.Id>).` y no mutar nada (verificar con `Undo` vacío y registro sin cambios).
8. Repetir en Windows 10 22H2 con snapshot equivalente; documentar diferencias de códigos WMI y tiempos.
