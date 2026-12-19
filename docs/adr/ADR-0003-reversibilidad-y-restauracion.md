# ADR-0003 — Reversibilidad declarada y restauración mínima

- **Estado**: aceptado (paso 8b)
- **Sustituye**: la regla del paso 6 «`RestoreLevel.None` exige `Risk >= High`» de `CapabilityRules`
- **Contexto de código**: `src/Evo.Core/Enums/Primitives.cs` (`Reversibility`),
  `src/Evo.Core/Models/{CapabilityContract,CapabilityRules}.cs`,
  `src/Evo.Catalog/{Model/CapabilityDefinition.cs,CatalogValidator.cs}`

## Contexto

La regla del paso 6 mezclaba dos cosas distintas en una sola condición: *cuánto se
puede deshacer* y *cuánto hay que avisar*. Decía «si no restauras nada, el riesgo
tiene que ser alto», lo que permitía dos errores simétricos:

1. Una limpieza trivial e irreversible (borrar temporales, volcar dumps) tenía que
   declararse `High` para pasar el validador. El aviso quedaba inflado.
2. Una operación de riesgo medio que sí se puede deshacer no estaba obligada a
   declarar cómo se deshace: bastaba con poner `RestorePoint` y no había ninguna
   comprobación de que la restauración declarada fuese coherente con el efecto.

Además, el catálogo no distinguía «no hay nada que restaurar porque no se cambia
estado persistente» de «no hay nada que restaurar porque el cambio es
irrecuperable». Son dos situaciones con confirmaciones muy distintas.

## Decisión

Se añade un enum obligatorio `Reversibility` con tres miembros y una tabla de
compatibilidad en `CapabilityRules.ValidateReversibility`:

| `Reversibility` | `Restore` exigido | `Risk` permitido | `Confirmation` mínima |
| --- | --- | --- | --- |
| `Reversible` | `>= SessionUndo` **y** `>=` el mínimo por riesgo | cualquiera | mínimo por riesgo |
| `NothingToRestore` | exactamente `None` | `<= Medium` | mínimo por riesgo |
| `Irreversible` | exactamente `None` | `>= High` | mínimo por riesgo: `SummaryAndRestorePoint` para `High`, `TypeOperationName` para `Critical` |

Reglas derivadas:

- **`Reversible ⇒ Restore >= SessionUndo`**. Si el efecto toca estado persistente
  y se declara reversible, tiene que existir al menos un diario de deshacer de
  sesión. `RestorePoint` insinúa un punto de restauración del sistema, así que
  para `High`/`Critical` se sigue exigiendo `RestorePoint` o `FullBackup`.
- **`NothingToRestore ⇒ Restore = None` sólo con `Risk <= Medium`**. Es el caso de
  borrar ficheros efímeros: no queda estado que revertir y el daño máximo está
  acotado. Si el riesgo sube a `High`, la única salida honesta es declararse
  `Irreversible` y asumir la confirmación fuerte.
- **`Irreversible ⇒ Restore = None`, `Risk >= High` y `Confirmation >= el mínimo de su riesgo`**.
  Para `High`, el mínimo es `SummaryAndRestorePoint`; para `Critical`, es
  `TypeOperationName`, según el mapa de `minimum_confirmation` que aplica el test
  `test_las_ramas_de_reversibilidad_cumplen_la_adr_0003`.
- La comprobación es un **error de catálogo** (`R-RISK`) y no un aviso: un
  catálogo incoherente no debe cargarse.

El campo es obligatorio en el JSON (`reversibility`), se sitúa justo después de
`restore` y su ausencia produce `R-RISK` con el nombre del campo en el mensaje.
`CapabilityDefinition.Reversibility` es `Reversibility?` en el DTO y
`ToContract()` aplica `Reversible` por defecto **sólo** para no romper dobles de
test; el validador nunca ve el valor por defecto.

## Justificación

- Separar las dos dimensiones hace que el aviso al usuario sea proporcional al
  daño real, no al capricho de quien escribe el catálogo.
- La tabla es comprobable sin ejecutar Windows: es una función pura sobre tres
  enums, y por eso se puede cubrir con tests unitarios en Linux/Windows.
- `Irreversible` obliga a declarar en `provenance` qué se pierde; el campo pasa a
  ser la fuente de verdad para el texto de confirmación de la UI.

## Consecuencias

- Reclasificación de las 24 capacidades de la oleada 1 más
  `cleanup.winsxs.resetbase`: 4 `NothingToRestore`, 9 `Irreversible`,
  12 `Reversible` (una de ellas, `privacy.ceip.tasks`, baja de
  `Medium/RestorePoint` a `Low/SessionUndo`).
- `cleanup.winsxs.resetbase` nace como capacidad aparte de
  `cleanup.winsxs.component` porque `/ResetBase` elimina los componentes
  sustituidos y hace imposible desinstalar actualizaciones; ambas se declaran
  mutuamente en `conflictsWith`.
- Tests: `tests/Evo.Core.Tests/ReversibilityTests.cs` (13 casos, incluido el
  mínimo por riesgo y la tabla completa de aceptación/rechazo) y la comprobación
  de que `Enum.GetNames<Reversibility>()` no cambia de tamaño sin test.
- Cambios de `Risk`/`Restore`/`Confirmation` respecto al paso 8: ver
  `docs/reports/paso8b.md`, tabla T2. Ningún cambio sube el riesgo sin bajar el
  `Restore` correspondiente.

## Anexo v6 — razones basadas en los pins para las capacidades irreversibles y sección 14

Conteo medido con `python3` sobre `catalog/capabilities/*.json`: **17 capacidades `Irreversible`** (antes 16; +1 por `debloat.widgets.remove`, etapa 21). La tabla siguiente identifica el efecto no recuperable y el hecho fijado que lo sustenta; las 24 capacidades de sección 14 están detalladas después, sin excepción. `Irreversible` se reserva para cambios persistentes cuyo estado anterior no puede capturarse y para los que el pin no declara operación inversa. Si existe inverso explícito o estado anterior capturable, la clasificación es `Reversible`, con los mínimos de Restore y Confirmation de esta ADR. Las consultas y las acciones transitorias sin estado persistente se declaran `NothingToRestore`.

### Capacidades irreversibles fuera de sección 14

| ID | Razón de irreversibilidad basada en el pin |
| --- | --- |
| `cleanup.recycle.bin` | El pin vacía la Papelera (`StateFlags0064=2`); los archivos borrados no están en una ubicación de restauración declarada. Evidencia del pin: `atlas/package/Executables/AtlasModules/Scripts/Install/Tasks/Invoke-DiskCleanup.ps1`. |
| `cleanup.winsxs.component` | `dism /StartComponentCleanup` elimina versiones sustituidas de componentes; no hay diario de undo del motor para recrear la copia local. Evidencia del pin: `atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-FeaturesPhase.ps1:128; winutil/config/tweaks.json#WPFTweaksDiskCleanup`. |
| `cleanup.winsxs.resetbase` | DISM `/ResetBase` elimina componentes sustituidos y hace que las actualizaciones instaladas dejen de poder desinstalarse. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksDiskCleanup:1188`. |
| `debloat.appx.consumer` | El pin desinstala paquetes AppX provisionados/de usuario y elimina datos locales; no declara copia/restauración de esos datos. Evidencia del pin: `atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Appx/Domain/Removal.ps1; winutil/config/appx.json`. |
| `debloat.cortana.remove` | El pin desinstala el paquete Cortana; no incluye la operación de reinstalación y disponibilidad depende de build. Evidencia del pin: `atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Appx/Domain/Removal.ps1 (Microsoft.549981C3F5F10*)`. |
| `debloat.onedrive.uninstall` | El pin desinstala OneDrive y aplica `icacls /deny`; no incluye en la misma operación un deshacer para el ACL ni copia de estado. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksRemoveOneDrive`. |
| `debloat.copilot.remove` | El pin ejecuta `Remove-AppxPackage -AllUsers`; no declara una operación inversa de reinstalación en la capacidad. Evidencia del pin: `atlas/Tweaks/qol/taskbar/disable-copilot.psd1:6-9; atlas/Toggles/General/Copilot.ps1:18,42,52,59,71`. |
| `debloat.telemetry.appx` | El pin desinstala paquetes AppX; no registra los paquetes/datos anteriores ni declara operación inversa. Evidencia del pin: `winutil/config/appx.json; atlas/Atlas.Appx/Domain/Removal.ps1`. |
| `debloat.edge.remove` | El pin elimina Edge; no registra el estado anterior ni declara restauración dentro de esta capacidad. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksRemoveEdge`. |
| `debloat.explorer.auto-folder-discovery` | El pin borra `Shell\Bags` y `BagMRU`; Windows puede regenerarlos, pero no restaura los valores previos borrados. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksDisableExplorerAutoDiscovery`. |
| `debloat.drivers.razer` | Además de escribir políticas, el pin elimina `%SystemRoot%\Installer\Razer\*`; los instaladores borrados no se restauran desde el diario. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksRazerBlock`. |
| `debloat.drivers.logitech` | El pin detiene el asistente y elimina su directorio bajo `Program Files`; no guarda una copia para restaurar los binarios. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksLogiBlock`. |
| `debloat.network.adobe-blocklist` | El pin añade contenido remoto a `hosts`; no guarda las líneas exactas que añadió para deshacerlas después. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksBlockAdobeNet`. |
| `debloat.widgets.remove` | El pin elimina paquetes Appx de widgets (WidgetsPlatformRuntime y Client.WebExperience) y detiene procesos Widget; no declara reinstalación. Evidencia del pin: `winutil/config/tweaks.json#WPFTweaksWidget`. |

### Las 24 capacidades de sección 14: clasificación y evidencia del pin

Cada fila cita el efecto que se midió en el pin fijado en `provenance` del catálogo. Para operaciones de solo lectura, la razón de `NothingToRestore` es que no escriben estado persistente; las acciones transitorias que solo reinician una interfaz o limpian una caché regenerable quedan explicadas en su fila. Las dos operaciones reversibles conmutables (Safe Mode y NoTelemetry) declaran el estado inverso del propio pin; el toggle NoTelemetry especifica `NoStateRecord`, por lo que la selección opuesta es una operación nueva y no un undo automático de sesión.

| ID | Clasificación | Razón y evidencia del pin |
| --- | --- | --- |
| `privacy.telemetry.no-telemetry-package` | `Reversible` / `RestorePoint` | Línea 474 inventario sección 14: Telemetry Components. El menú interactivo elige Add o Remove; las funciones Add-AtlasTelemetryPackageToggle y Remove-AtlasTelemetryPackageToggle solicitan instalar o retirar el paquete CBS Atlas NoTelemetry, con reinicio ofrecido por el toggle (archivo:línea atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1 y TelemetryComponents.ps1). No detiene DiagTrack ni escribe AllowTelemetry. La reversión real es elegir el estado opuesto Add/Remove; el pin declara NoStateRecord, por lo que no genera un diario automático de sesión. Requiere acción de gestión de paquetes del motor (ADR-0005, pendiente). |
| `repair.disk-check` | `NothingToRestore` / `None` | Línea 452 inventario sección 14: System Corruption Scan incluye el paso chkdsk /scan /perf (archivo:línea winutil/functions/public/Invoke-WPFSystemRepair.ps1:14-15). La fila también mapea por separado los otros pasos del flujo a repair.sfc-scan y repair.dism-restore-health. |
| `repair.dism-restore-health` | `Irreversible` / `None` | Líneas 453 y 472 inventario sección 14: DISM /Online /Cleanup-Image /RestoreHealth en WinUtil (Invoke-WPFSystemRepair.ps1:34) y Atlas (RepairWindowsComponents.ps1:14). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). |
| `repair.dns-benchmark` | `NothingToRestore` / `None` | Línea 463 inventario sección 14: DNS Benchmark. Efecto NO expresable por el motor (2D): Get-WinUtilDNSBenchmark mide la latencia TCP del puerto 53 de proveedores DNS (archivo:línea winutil/functions/private/Get-WinUtilDNSBenchmark.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.edge-state-detection` | `Reversible` / `RestorePoint` | Línea 476 inventario sección 14: Test-EdgeState.cmd:82-84 invoca Remove-Edge.ps1 con -InstallWebView y -InstallEdge. Remove-Edge.ps1 implementa -UninstallEdge y la ruta correspondiente elimina Edge (Remove-Edge.ps1:55,915-925); -InstallEdge instala Edge (Remove-Edge.ps1:979-981). La operación inversa es explícita; Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.environment-report` | `NothingToRestore` / `None` | Líneas 459 y 460 inventario sección 14: Environment Report y Export Environment Report. Efecto NO expresable por el motor (2D): Get-WinUtilEnvironmentReport recolecta datos del entorno (archivo:línea winutil/functions/private/Get-WinUtilEnvironmentReport.ps1) e Invoke-WPFExportEnvironmentReport los exporta a JSON (archivo:línea winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56 llama a Get-WinUtilEnvironmentReport). Son un solo efecto: el usuario ve un informe exportado. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.explorer-restart` | `NothingToRestore` / `None` | Línea 470 inventario sección 14: Fix Explorer Runtime Error. Efecto NO expresable por el motor (2D): taskkill explorer.exe y Start-Process explorer.exe (archivo:línea winutil/functions/private/Invoke-WinUtilExplorerUpdate.ps1:37). No cambia estado persistente; el Explorador se reinicia solo. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.installed-appx-detection` | `NothingToRestore` / `None` | Línea 461 inventario sección 14: Installed APPX Detection. Efecto NO expresable por el motor (2D): Get-WinUtilInstalledAPPX obtiene los nombres de los paquetes AppX instalados (archivo:línea winutil/functions/private/Get-WinUtilInstalledAPPX.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.microsoft-store-reset` | `NothingToRestore` / `None` | Línea 471 inventario sección 14: Fix Microsoft Store Issues. Efecto NO expresable por el motor (2D): wsreset -i (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601). wsreset -i vuelve a registrar frameworks de Store y actualiza la app de compras en segundo plano (Update-Windows.ps1:1588-1605); no restaura versiones ni registra una Store ausente para el usuario. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.network-adapter-defaults` | `Reversible` / `RestorePoint` | Línea 468 inventario sección 14: DefaultAtlasNetwork.ps1 selecciona el modo Atlas o Windows; Set-AtlasNetworkDefaults admite ambos modos y el modo Windows restablece pilas y dispositivos (DefaultAtlasNetwork.ps1:1-18; Defaults.ps1:279-307). Es el inverso explícito del modo Atlas, que escribe `'0'` en propiedades gestionadas de ahorro de energía (Defaults.ps1:106-115,163-186). Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.network-configuration-reset` | `Reversible` / `RestorePoint` | Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta `netsh winsock reset` y `netsh int ip reset`. El estado anterior es legible con `netsh int ip show config`, `netsh winsock show catalog` y `netsh dump`; son comandos de Windows, NO VERIFICADO en este entorno porque no hay Windows. El pin no ofrece operación propia para reponerlo. Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.ntp-fix` | `Reversible` / `RestorePoint` | Línea 458 inventario sección 14: el pin sustituye `time.windows.com` por `pool.ntp.org` mediante `manualpeerlist:"pool.ntp.org,0x8"` y `syncfromflags:MANUAL`, y resincroniza w32time (Invoke-WPFFixesNTPPool.ps1:7-15). El servidor actual se puede consultar antes del cambio y capturar para reponerlo. Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.package-log-summary` | `NothingToRestore` / `None` | Línea 464 inventario sección 14: Package Log Summary. Efecto NO expresable por el motor (2D): Get-WinUtilPackageLogSummary resume los paquetes instalados con su identificador de origen (archivo:línea winutil/functions/private/Get-WinUtilPackageLogSummary.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.process-explorer-install-removal` | `Reversible` / `SessionUndo` | Línea 475 inventario sección 14: Install-AtlasProcessExplorerPackage instala el paquete (ProcessExplorer-Package.ps1:659-665); Restore-AtlasProcessExplorerIntegration repone la integración (ProcessExplorer-Package.ps1:668-699) y Uninstall-AtlasProcessExplorerPackage lo retira (ProcessExplorer-Package.ps1:737-743). |
| `repair.recent-logs` | `NothingToRestore` / `None` | Línea 465 inventario sección 14: Recent Logs. Efecto NO expresable por el motor (2D): Get-WinUtilRecentLogs concatena los registros de sesión (archivo:línea winutil/functions/private/Get-WinUtilRecentLogs.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.safe-mode` | `Reversible` / `RestorePoint` | Línea 473 inventario sección 14: Safe Mode. Efecto NO expresable por el motor (2D): Set-AtlasSafeModeBoot configura el arranque en modo seguro a través de bcdedit (archivo:línea atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/SafeMode.ps1 y atlas/docs/catalog/toggles.md:1125). El mismo toggle declara el estado Exit como operación inversa explícita. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.service-state-backup` | `NothingToRestore` / `None` | Línea 478 inventario sección 14: Service State Backup. Efecto NO expresable por el motor (2D): Export-AtlasServicesBackup exporta el estado de servicios (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.service-state-restoration` | `Reversible` / `RestorePoint` | Línea 479 inventario sección 14: ResetServices permite seleccionar WindowsBackup o AtlasBackup (Invoke-AtlasResetServices.ps1:112-114; Restore-AtlasServiceDefaults.ps1:72-84). Atlas.Services lee/exporta los DWORD `Start` y los restaura desde una copia .reg (Backup.ps1:18-60,115-147,150-203); `backup-services.ps1:4-5` crea `atlasServices.reg` y `Invoke-ServicesPhase.ps1:21-23` crea `winServices.reg`. Se reponen los valores `Start` que contienen los snapshots. Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.sfc-scan` | `Irreversible` / `None` | Líneas 454 y 472 inventario sección 14: sfc /scannow en WinUtil (Invoke-WPFSystemRepair.ps1:29) y Atlas (RepairWindowsComponents.ps1:21). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). |
| `repair.system-health-check` | `NothingToRestore` / `None` | Línea 467 inventario sección 14: Atlas Health Check. Efecto NO expresable por el motor (2D): Test-AtlasHealth.ps1 genera el informe de salud del sistema y AtlasHealth.ps1 lo ejecuta (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 y atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.tweak-state-detection` | `NothingToRestore` / `None` | Línea 462 inventario sección 14: Tweak State Detection. Efecto NO expresable por el motor (2D): Get-WinUtilTweaksStateReport detecta el estado de los ajustes (archivo:línea winutil/functions/private/Get-WinUtilTweaksStateReport.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.windows-installer-errors` | `Reversible` / `RestorePoint` | Línea 469 inventario sección 14: Permissions.ps1:65 obtiene el ACL con Get-Acl antes de reemplazar sus reglas; el estado anterior es capturable y se puede reponer (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1:63-84). Risk High y Confirmation SummaryAndRestorePoint se mantienen. |
| `repair.winget-reinstall` | `Irreversible` / `None` | Línea 457 inventario sección 14: Invoke-WPFFixesWinget.ps1:12 llama a Install-WinUtilWinget -Force; Install-WinUtilWinget.ps1:26-28 instala proveedor y módulo y ejecuta `Repair-WinGetPackageManager -AllUsers`. El estado se puede consultar, pero el pin instala la versión vigente y no declara operación para reponer la versión anterior. |
| `repair.winget-trust-verification` | `NothingToRestore` / `None` | Línea 477 inventario sección 14: Winget Trust Verification. Efecto NO expresable por el motor (2D): Test-TrustedWinget.ps1 verifica la fuente confiable de Winget con Assert-AtlasTrustedWingetSource (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
### Consecuencias v6 y pruebas

- `repair.system-corruption-scan` deja de ser una capacidad compuesta: CHKDSK se asigna a `repair.disk-check`; SFC y DISM conservan IDs únicos y se enlazan a las líneas 452/472 cuando ambas acciones aparecen.
- Se eliminan `repair.windows-components` y el ID duplicado de red; `repair.network-adapter-defaults` reemplaza el identificador marcado por producto. `repair.network-adapter-defaults` dispone del modo Windows como inverso explícito; `repair.windows-installer-errors` obtiene el ACL previo con Get-Acl; `repair.ntp-fix` permite capturar el servidor NTP actual. Las tres son `Reversible` con RestorePoint para Risk High.
- `privacy.telemetry.no-telemetry-package` se declara `Reversible` porque el pin ofrece explícitamente Add y Remove como estados opuestos; ambos se consignan en la evidencia técnica del pin. `variants` se limita al enum válido (`Evo`, `Atlas`). El pin marca `NoStateRecord`, por lo que la alternativa no constituye un undo de sesión.
- Safe Mode se declara reversible porque el pin ofrece el estado `Exit` opuesto. `repair.process-explorer-install-removal` es reversible porque el pin declara instalación, desinstalación y restauración de integración.
- `repair.network-configuration-reset` se declara `Reversible / RestorePoint`: la configuración IP y Winsock es legible con comandos de Windows, aunque el pin no ofrece una operación propia para reponerla; esos comandos quedan NO VERIFICADO en este entorno sin Windows. `repair.service-state-restoration` se declara `Reversible` porque `backup-services.ps1:4-5` y `Invoke-ServicesPhase.ps1:21-23` crean snapshots Atlas/Windows que Atlas.Services restaura a partir de los valores Start; conserva Risk High, RestorePoint y SummaryAndRestorePoint.
- La prueba `tests/test_paso8c.py::test_el_adr_0003_tiene_el_anexo_de_las_irreversibles` compara el conteo medido de 17 con el anexo y exige una entrada por cada ID irreversible. `tests/test_paso9c_v4.py` comprueba capacidades y mapeos de sección 14, incluyendo NoTelemetry y los IDs de CHKDSK/SFC/DISM.
- Los campos de `Risk`, `Restore` y `Confirmation` siguen la matriz normativa de este ADR; las capacidades irreversibles exigen `Risk=High`, `Restore=None` y `Confirmation=SummaryAndRestorePoint`.
- La disponibilidad de reinstalación para Cortana y paquetes dependientes de build no se extrapola más allá de lo que el pin declara; cualquier ruta no fijada permanece marcada `NO VERIFICADO`.
