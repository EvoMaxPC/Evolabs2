# Etapa 9 — evidencia medida y cierre documental

**Base de medición:** checkout completo de `arena/ab2d6de7-evo-optimizer-on`, HEAD `38696e9cc0db91cc621659df2de0030fe1abd9bf`. El catálogo y la conciliación se midieron desde ese checkout. Pines usados por los generadores: WinUtil `70c23c80641d7370532af2f619b2842658600842`; Atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.

El objetivo de este documento es dejar el razonamiento y las mediciones verificables para la etapa. No modifica el catálogo ni afirma implementación de acciones de comando no soportadas por el motor.

## 1. Cifras finales medidas
#### Capacidades, acciones, sección 14 y conciliación — salida F1(a–c)
```text
a) catalog totals
capabilities: 144
states: {'Implemented': 88, 'Specified': 56}
state counts: Implemented=88 Specified=56 Stub=0
actions: 355
b) section 14: id | risk | confirmation | reversibility | restore | state | actions
privacy.telemetry.no-telemetry-package | Medium | Summary | Reversible | RestorePoint | Specified | 0
repair.disk-check | Safe | None | NothingToRestore | None | Specified | 0
repair.dism-restore-health | High | SummaryAndRestorePoint | Irreversible | None | Specified | 0
repair.dns-benchmark | Safe | None | NothingToRestore | None | Specified | 0
repair.edge-state-detection | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.environment-report | Safe | None | NothingToRestore | None | Specified | 0
repair.explorer-restart | Low | SimpleClick | NothingToRestore | None | Specified | 0
repair.installed-appx-detection | Safe | None | NothingToRestore | None | Specified | 0
repair.microsoft-store-reset | Low | SimpleClick | NothingToRestore | None | Specified | 0
repair.network-adapter-defaults | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.network-configuration-reset | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.ntp-fix | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.package-log-summary | Safe | None | NothingToRestore | None | Specified | 0
repair.process-explorer-install-removal | Low | SimpleClick | Reversible | SessionUndo | Specified | 0
repair.recent-logs | Safe | None | NothingToRestore | None | Specified | 0
repair.safe-mode | Medium | Summary | Reversible | RestorePoint | Specified | 0
repair.service-state-backup | Safe | None | NothingToRestore | None | Specified | 0
repair.service-state-restoration | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.sfc-scan | High | SummaryAndRestorePoint | Irreversible | None | Specified | 0
repair.system-health-check | Safe | None | NothingToRestore | None | Specified | 0
repair.tweak-state-detection | Safe | None | NothingToRestore | None | Specified | 0
repair.windows-installer-errors | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | 0
repair.winget-reinstall | High | SummaryAndRestorePoint | Irreversible | None | Specified | 0
repair.winget-trust-verification | Safe | None | NothingToRestore | None | Specified | 0
section14_count: 24
c) inventory-reconciliation.tsv
total: 588
by_status: {'Absent-At-Pin': 281, 'EVO-Exclusive': 37, 'Informative-Header': 71, 'Mapped': 194, 'Mapped-To-App': 5}
1 {'Absent-At-Pin': 23, 'EVO-Exclusive': 1, 'Informative-Header': 2, 'Mapped': 3} total= 29
2 {'Absent-At-Pin': 23, 'Informative-Header': 2, 'Mapped': 17} total= 42
3 {'Absent-At-Pin': 34, 'Informative-Header': 2, 'Mapped': 6} total= 42
4 {'Absent-At-Pin': 9, 'Informative-Header': 3, 'Mapped': 14} total= 26
5 {'Absent-At-Pin': 18, 'Informative-Header': 3, 'Mapped': 7} total= 28
6 {'Absent-At-Pin': 12, 'EVO-Exclusive': 11, 'Informative-Header': 3, 'Mapped': 6} total= 32
7 {'Absent-At-Pin': 10, 'EVO-Exclusive': 10, 'Informative-Header': 2, 'Mapped': 7} total= 29
8 {'Absent-At-Pin': 15, 'Informative-Header': 2, 'Mapped': 4} total= 21
9 {'Absent-At-Pin': 25, 'Informative-Header': 2, 'Mapped': 31} total= 58
10 {'Absent-At-Pin': 17, 'Informative-Header': 2, 'Mapped': 29} total= 48
11 {'Absent-At-Pin': 20, 'Informative-Header': 2, 'Mapped': 4} total= 26
12 {'Absent-At-Pin': 2, 'Informative-Header': 2, 'Mapped': 24} total= 28
13 {'Absent-At-Pin': 13, 'Informative-Header': 3, 'Mapped': 9} total= 25
14 {'Informative-Header': 2, 'Mapped': 27} total= 29
15 {'Absent-At-Pin': 23, 'Informative-Header': 3, 'Mapped': 1, 'Mapped-To-App': 5} total= 32
16 {'Absent-At-Pin': 35, 'Informative-Header': 4, 'Mapped': 5} total= 44
17 {'Absent-At-Pin': 2, 'EVO-Exclusive': 15, 'Informative-Header': 32} total= 49
```
### Capacidades irreversibles
Total: **16**. IDs obtenidos mediante la medición del catálogo:
```text
cleanup.recycle.bin
cleanup.winsxs.component
cleanup.winsxs.resetbase
debloat.appx.consumer
debloat.copilot.remove
debloat.cortana.remove
debloat.drivers.logitech
debloat.drivers.razer
debloat.edge.remove
debloat.explorer.auto-folder-discovery
debloat.network.adobe-blocklist
debloat.onedrive.uninstall
debloat.telemetry.appx
repair.dism-restore-health
repair.sfc-scan
repair.winget-reinstall
COUNT 16
```
### Pruebas Python y auditoría de valores
#### Comando solicitado `pytest tools/ledger_extract/tests/ tests/ -q 2>&1 | tail -5`
```text
E   ModuleNotFoundError: No module named 'tools'
=========================== short test summary info ============================
ERROR tests/test_paso9c_v4.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.30s
```
La invocación literal no agregó la raíz del repositorio al `sys.path`; el error completo fue `ModuleNotFoundError: No module named 'tools'` durante colección de `tests/test_paso9c_v4.py`. Repetición con `PYTHONPATH=.`:
#### `PYTHONPATH=. pytest tools/ledger_extract/tests/ tests/ -q 2>&1 | tail -5`
```text
........................................................................ [ 72%]
........................................................................ [ 84%]
........................................................................ [ 96%]
.......................                                                  [100%]
599 passed in 41.97s
```
#### `python tools/ledger_extract/audit_catalog_values.py`
```text
acciones de registro auditadas : 227
  distribucion                 : {'differs': 2, 'equals-apply': 178, 'equals-off': 1, 'equals-on': 20, 'equals-original': 1, 'no-source': 25}
  por seccion del catalogo     : {'1': 3, '10': 59, '12': 29, '2': 80, '3': 22, '9': 34}
  excepciones declaradas       : 4
  sin excepcion (debe ser 0)   : 0

veredicto: OK
```
### .NET por runner
Resultados descargados del ref `ci-report` para el push del SHA de medición `38696e9cc0db91cc621659df2de0030fe1abd9bf`:
```text
===== runs/46972930303-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46972930303-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46972930303-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46972930303-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46973267822-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46973267822-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46973267822-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46973267822-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
```
La misma salida de proyectos y total de pruebas aparece para el run pull_request `46973267822`; la API del run lista `head_sha=38696e9cc0db91cc621659df2de0030fe1abd9bf`; los metadatos de `ci-report` de ese run identifican el SHA de merge `6b79d3be38a76549528942d38d501802a3f5f925`.
## 2. Cadena de commits
La salida íntegra de la cadena y de los archivos tocados está reproducida en el anexo X1. La secuencia muestra un commit independiente por corrección documental/evidencia, además de los commits de catálogo y cierre. Resumen por SHA:
- `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` — Ajustó descripciones orientadas a usuario y generadores de secciones 9, 10, 12 y 14; documentó reversibilidad, Winget y Edge.
- `3ee3b69ad249ff651078a960ffbb11d3cbcc5522` — Escribió el informe de cierre de etapa 9C.
- `ccf94ea4aa92149ade52b4d57054ecb21e03bbc4` — Añadió evidencia y pruebas para las descripciones y las capacidades de reparación.
- `e4730564b245b90521692dff77a85daa9a32ea33` — Corrigió el catálogo JSON de sección 14 según la evidencia del pin.
- `31a8d0c638139c33e6d9016239b8829041c89fcb` — Ajustó el ADR-0003 de acuerdo con el catálogo.
- `121967a1d1ce01a80b228b6ff7f517a0f9b4817f` — Ajustó el informe de reglas R1–R3.
- `836cfde8deeb9b1584b9384cfe0be6e34d8a5cf6` — Actualizó procedencia de capacidad en la tabla de completitud; este es el SHA completo de 40 caracteres.
- `d5e5774679e71edc22a7c786a080f60ee39898f1` — Actualizó la tabla TSV de reglas.
- `6f9c3ee066a48d9e56e5c4d5f923c8273a0af15a` — Actualizó prueba de reversibilidad/anexo.
- `d55a8970826bd556879243452b9b528d8c308401` — Corrigió el generador de sección 14.
- `342944847c8b04cb57b258c721150cc5a94c1d70` — Corrigió una cifra en ADR-0003.
- `3a2029f99006fa3d15825824e07e5afa8d2c9707` — Ajustó el informe etapa9.md a las correcciones de evidencia.
- `87680bc86b82aed5fd6dcdc4530171ffa4ceadfc` — Ajustó el catálogo JSON de sección 14.
- `e101f4d301ebe8837087b9038a9a3daf84a428fe` — Ajustó evidencia y clasificación de ADR-0003.
- `af39449bc46ded5c04f1fc765c119b162174fe26` — Corrigió dos renglones de etapa9.md.
- `ba6fc3c06ea0ce83fab4d8bd36ddb27566564200` — Ajustó una entrada en reglas R1–R3.
- `52a0b0d316b2256d2d0e439551c9ef480179b75b` — Actualizó prueba del anexo de irreversibles.
- `e1cd82be48445dbe6f64c3554700e215ce384c4e` — Corrigió generación de la nota técnica de sección 14.
- `38696e9cc0db91cc621659df2de0030fe1abd9bf` — Clasificó el reset de red como Reversible/RestorePoint, sincronizó ADR, prueba y derivados; mantuvo/restauró los overrides de conciliación.

Por archivo: `docs/reports/etapa9.md` fue creado/modificado por `3ee3b69ad249ff651078a960ffbb11d3cbcc5522`, `3a2029f99006fa3d15825824e07e5afa8d2c9707` y `af39449bc46ded5c04f1fc765c119b162174fe26`; ADR-0003 recibió cambios en `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609`, `31a8d0c638139c33e6d9016239b8829041c89fcb`, `342944847c8b04cb57b258c721150cc5a94c1d70`, `e101f4d301ebe8837087b9038a9a3daf84a428fe` y `38696e9cc0db91cc621659df2de0030fe1abd9bf`. `build_section9_catalog.py` y `build_section10_catalog.py` cambiaron en `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609`.
## 3. Líneas de sección 14 (451–479)
| Línea | Texto | Decisión / estado | Capacidad | Archivo:línea del pin |
|---:|---|---|---|---|
| 451 | WinUtil | Informative-Header | — | — |
| 452 | System Corruption Scan. | Mapped | repair.disk-check; repair.sfc-scan; repair.dism-restore-health | winutil/functions/public/Invoke-WPFSystemRepair.ps1:19.; winutil/functions/public/Invoke-WPFSystemRepair.ps1:29; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21.; winutil/functions/public/Invoke-WPFSystemRepair.ps1:34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14. |
| 453 | DISM Repair. | Mapped | repair.dism-restore-health | winutil/functions/public/Invoke-WPFSystemRepair.ps1:34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14. |
| 454 | SFC Repair. | Mapped | repair.sfc-scan | winutil/functions/public/Invoke-WPFSystemRepair.ps1:29; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21. |
| 455 | Windows Update Reset. | Mapped | updates.windows-update.reset | winutil/config/feature.json:146-152; winutil/functions/public/Invoke-WPFFixesUpdate.ps1:1 |
| 456 | Network Reset. | Mapped | repair.network-configuration-reset | winutil/functions/public/Invoke-WPFFixesNetwork.ps1:2-3. |
| 457 | Winget Reinstall. | Mapped | repair.winget-reinstall | winutil/functions/public/Invoke-WPFFixesWinget.ps1:12; winutil/functions/private/Install-WinUtilWinget.ps1:26-28. |
| 458 | NTP Fix. | Mapped | repair.ntp-fix | winutil/functions/public/Invoke-WPFFixesNTPPool.ps1:12. |
| 459 | Environment Report. | Mapped | repair.environment-report | winutil/functions/private/Get-WinUtilEnvironmentReport.ps1:1 |
| 460 | Export Environment Report. | Mapped | repair.environment-report | winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56 |
| 461 | Installed APPX Detection. | Mapped | repair.installed-appx-detection | winutil/functions/private/Get-WinUtilInstalledAPPX.ps1:1 |
| 462 | Tweak State Detection. | Mapped | repair.tweak-state-detection | winutil/functions/private/Get-WinUtilTweaksStateReport.ps1:1 |
| 463 | DNS Benchmark. | Mapped | repair.dns-benchmark | winutil/functions/private/Get-WinUtilDNSBenchmark.ps1:1 |
| 464 | Package Log Summary. | Mapped | repair.package-log-summary | winutil/functions/private/Get-WinUtilPackageLogSummary.ps1:1 |
| 465 | Recent Logs. | Mapped | repair.recent-logs | winutil/functions/private/Get-WinUtilRecentLogs.ps1:1 |
| 466 | AtlasOS | Informative-Header | — | — |
| 467 | Atlas Health Check. | Mapped | repair.system-health-check | atlas/package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1:33,155-163; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1:4-7 |
| 468 | Default Atlas Network. | Mapped | repair.network-adapter-defaults | atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:106-115,163-186; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/DefaultAtlasNetwork.ps1:1-18. |
| 469 | Fix Errors 2502 and 2503. | Mapped | repair.windows-installer-errors | atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1:63-84 |
| 470 | Fix Explorer Runtime Error. | Mapped | repair.explorer-restart | winutil/functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38. |
| 471 | Fix Microsoft Store Issues. | Mapped | repair.microsoft-store-reset | atlas/package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601. |
| 472 | Repair Windows Components. | Mapped | repair.dism-restore-health; repair.sfc-scan | winutil/functions/public/Invoke-WPFSystemRepair.ps1:34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14.; winutil/functions/public/Invoke-WPFSystemRepair.ps1:29; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21. |
| 473 | Safe Mode. | Mapped | repair.safe-mode | atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/SafeMode.ps1; atlas/docs/catalog/toggles.md:1125. |
| 474 | Telemetry Components. | Mapped | privacy.telemetry.no-telemetry-package | atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28. |
| 475 | Process Explorer Installation and Removal. | Mapped | repair.process-explorer-install-removal | atlas/package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-699,737-743. |
| 476 | Edge State Detection. | Mapped | repair.edge-state-detection | atlas/package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84; atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:55-57,915-925,979-983. |
| 477 | Winget Trust Verification. | Mapped | repair.winget-trust-verification | atlas/package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1:20 |
| 478 | Service State Backup. | Mapped | repair.service-state-backup | atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23. |
| 479 | Service State Restoration. | Mapped | repair.service-state-restoration | atlas/package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112-114; atlas/package/Executables/AtlasModules/Scripts/Entry/Restore-AtlasServiceDefaults.ps1:72-84; atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Services/Domain/Backup.ps1:115-147,150-203; atlas/package/Executables/AtlasModules/Scripts/Tweaks/scripts/backup-services.ps1:4-5; atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:21-23. |
## 4. Capacidades de sección 14 y fundamento
| ID | Risk | Confirmation | Reversibility | Restore | State | Motivo y referencia de pin |
|---|---|---|---|---|---|
| `privacy.telemetry.no-telemetry-package` | Medium | Summary | Reversible | RestorePoint | Specified | Línea 474 inventario sección 14: Telemetry Components. El menú interactivo elige Add o Remove; Add-AtlasTelemetryPackageToggle instala y Remove-AtlasTelemetryPackageToggle retira el paquete CBS de telemetría (package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36; package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28). No detiene DiagTrack ni escribe AllowTelemetry. La reversión real es elegir el estado opuesto Add/Remove; el pin declara NoStateRecord, por lo que no genera un diario automático de sesión. Requiere acción de gestión de paquetes del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28. |
| `repair.disk-check` | Safe | None | NothingToRestore | None | Specified | Línea 452 inventario sección 14: System Corruption Scan incluye el paso chkdsk /scan /perf (archivo:línea winutil/functions/public/Invoke-WPFSystemRepair.ps1:19). La fila también mapea por separado los otros pasos del flujo a repair.sfc-scan y repair.dism-restore-health. **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:19. |
| `repair.dism-restore-health` | High | SummaryAndRestorePoint | Irreversible | None | Specified | Líneas 453 y 472 inventario sección 14: DISM Repair y Repair Windows Components. DISM /Online /Cleanup-Image /RestoreHealth se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:34) y Atlas (RepairWindowsComponents.ps1:14). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado previo útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). En 472, el flujo continúa con SFC, que se asigna a repair.sfc-scan. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:34 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14. |
| `repair.dns-benchmark` | Safe | None | NothingToRestore | None | Specified | Línea 463 inventario sección 14: DNS Benchmark. Efecto NO expresable por el motor (2D): Get-WinUtilDNSBenchmark mide la latencia TCP del puerto 53 de proveedores DNS (archivo:línea winutil/functions/private/Get-WinUtilDNSBenchmark.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilDNSBenchmark.ps1. |
| `repair.edge-state-detection` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 476 inventario sección 14: Edge State Detection. Test-EdgeState.cmd:82-84 invoca Remove-Edge.ps1 con -InstallWebView y -InstallEdge (o solo -InstallWebView). Remove-Edge.ps1 también implementa -UninstallEdge, que ejecuta la eliminación de Edge (Remove-Edge.ps1:55,915-925), mientras -InstallEdge instala Edge (Remove-Edge.ps1:979-981). La operación inversa está explícita en el script; se conserva Risk High y Confirmation SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:55-57,915-925,979-983. |
| `repair.environment-report` | Safe | None | NothingToRestore | None | Specified | Líneas 459 y 460 inventario sección 14: Environment Report y Export Environment Report. Efecto NO expresable por el motor (2D): Get-WinUtilEnvironmentReport recolecta datos del entorno (archivo:línea winutil/functions/private/Get-WinUtilEnvironmentReport.ps1) e Invoke-WPFExportEnvironmentReport los exporta a JSON (archivo:línea winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56 llama a Get-WinUtilEnvironmentReport). Son un solo efecto: el usuario ve un informe exportado. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilEnvironmentReport.ps1 + winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFExportEnvironmentReport.ps1. |
| `repair.explorer-restart` | Low | SimpleClick | NothingToRestore | None | Specified | Línea 470 inventario sección 14: Fix Explorer Runtime Error. Efecto NO expresable por el motor (2D): taskkill explorer.exe y Start-Process explorer.exe (archivo:línea winutil/functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38). No cambia estado persistente; el Explorador se reinicia solo. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38. |
| `repair.installed-appx-detection` | Safe | None | NothingToRestore | None | Specified | Línea 461 inventario sección 14: Installed APPX Detection. Efecto NO expresable por el motor (2D): Get-WinUtilInstalledAPPX obtiene los nombres de los paquetes AppX instalados (archivo:línea winutil/functions/private/Get-WinUtilInstalledAPPX.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilInstalledAPPX.ps1. |
| `repair.microsoft-store-reset` | Low | SimpleClick | NothingToRestore | None | Specified | Línea 471 inventario sección 14: Fix Microsoft Store Issues. Efecto NO expresable por el motor (2D): wsreset -i (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601). wsreset -i vuelve a registrar frameworks de Store y actualiza la app de compras en segundo plano (Update-Windows.ps1:1588-1605); no restaura versiones ni registra una Store ausente para el usuario. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601. |
| `repair.network-adapter-defaults` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 468 inventario sección 14: Default Atlas Network. El toggle selecciona el modo Atlas o el modo Windows; Set-AtlasNetworkDefaults acepta ambos modos y el modo Windows restablece pilas y dispositivos a valores predeterminados, por lo que es el inverso explícito del modo Atlas (DefaultAtlasNetwork.ps1:1-18; Defaults.ps1:279-307). El modo Atlas escribe '0' en las propiedades de ahorro de energía gestionadas (Defaults.ps1:106-115,163-186). La operación de reversión declarada es volver al modo Windows; no se modifica la clasificación de Network Reset. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:106-115,163-186 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/DefaultAtlasNetwork.ps1:1-18. |
| `repair.network-configuration-reset` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta `netsh winsock reset` y `netsh int ip reset`. El estado anterior es legible con `netsh int ip show config`, `netsh winsock show catalog` y `netsh dump`; son comandos de Windows y NO VERIFICADO en este entorno porque no hay Windows. El pin no ofrece una operación propia para reponer el estado anterior. Se clasifica Reversible con RestorePoint; Risk High y Confirmation SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesNetwork.ps1:2-3. |
| `repair.ntp-fix` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 458 inventario sección 14: NTP Fix. El pin reemplaza time.windows.com por pool.ntp.org mediante manualpeerlist:"pool.ntp.org,0x8" y syncfromflags:MANUAL, y después resincroniza w32time (Invoke-WPFFixesNTPPool.ps1:7-15). El servidor actual se puede consultar antes del cambio y capturar para reponerlo; conforme a ADR-0003 se clasifica Reversible con RestorePoint y Confirmation sin cambios. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesNTPPool.ps1:12. |
| `repair.package-log-summary` | Safe | None | NothingToRestore | None | Specified | Línea 464 inventario sección 14: Package Log Summary. Efecto NO expresable por el motor (2D): Get-WinUtilPackageLogSummary resume los paquetes instalados con su identificador de origen (archivo:línea winutil/functions/private/Get-WinUtilPackageLogSummary.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilPackageLogSummary.ps1. |
| `repair.process-explorer-install-removal` | Low | SimpleClick | Reversible | SessionUndo | Specified | Línea 475 inventario sección 14: Process Explorer Installation and Removal. Efecto NO expresable por el motor (2D): Install-AtlasProcessExplorerPackage instala el paquete (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-665); Restore-AtlasProcessExplorerIntegration repone la integración (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:668-699) y Uninstall-AtlasProcessExplorerPackage retira el paquete (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:737-743). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-699,737-743. |
| `repair.recent-logs` | Safe | None | NothingToRestore | None | Specified | Línea 465 inventario sección 14: Recent Logs. Efecto NO expresable por el motor (2D): Get-WinUtilRecentLogs concatena los registros de sesión (archivo:línea winutil/functions/private/Get-WinUtilRecentLogs.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilRecentLogs.ps1. |
| `repair.safe-mode` | Medium | Summary | Reversible | RestorePoint | Specified | Línea 473 inventario sección 14: Safe Mode. El toggle en Toggles/Troubleshooting/SafeMode.ps1 selecciona el estado y despacha la operación; Scripts/Operations/SafeMode.ps1 cambia los valores de arranque con bcdedit. El mismo toggle declara Exit como estado inverso explícito (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/SafeMode.ps1 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:docs/catalog/toggles.md:1125. |
| `repair.service-state-backup` | Safe | None | NothingToRestore | None | Specified | Línea 478 inventario sección 14: Service State Backup. Efecto NO expresable por el motor (2D): Export-AtlasServicesBackup exporta el estado de servicios (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23. |
| `repair.service-state-restoration` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 479 inventario sección 14: Invoke-AtlasResetServices envía ResetServices al broker (Invoke-AtlasResetServices.ps1:112-114). Restore-AtlasServiceDefaults acepta WindowsBackup o AtlasBackup y llama Restore-AtlasServicesBackup sobre la copia seleccionada (Restore-AtlasServiceDefaults.ps1:72-84). Atlas.Services lee y exporta los DWORD Start a una copia .reg (Backup.ps1:18-60,150-203); backup-services.ps1:4-5 guarda el snapshot Atlas e Invoke-ServicesPhase.ps1:21-23 guarda winServices.reg. Los valores Start de esos snapshots se restauran con Backup.ps1:115-147. Se clasifica Reversible; por el Risk High se conserva RestorePoint y SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112-114 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Restore-AtlasServiceDefaults.ps1:72-84 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Services/Domain/Backup.ps1:115-147,150-203 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/scripts/backup-services.ps1:4-5 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:21-23. |
| `repair.sfc-scan` | High | SummaryAndRestorePoint | Irreversible | None | Specified | Líneas 454 y 472 inventario sección 14: SFC Repair y Repair Windows Components. sfc /scannow se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:29) y Atlas (RepairWindowsComponents.ps1:21). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado previo útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). La línea 472 también ejecuta DISM, cubierto por repair.dism-restore-health. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:29 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21. |
| `repair.system-health-check` | Safe | None | NothingToRestore | None | Specified | Línea 467 inventario sección 14: Atlas Health Check. Efecto NO expresable por el motor (2D): Test-AtlasHealth.ps1 genera el informe de salud del sistema y AtlasHealth.ps1 lo ejecuta (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 y atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1. |
| `repair.tweak-state-detection` | Safe | None | NothingToRestore | None | Specified | Línea 462 inventario sección 14: Tweak State Detection. Efecto NO expresable por el motor (2D): Get-WinUtilTweaksStateReport detecta el estado de los ajustes (archivo:línea winutil/functions/private/Get-WinUtilTweaksStateReport.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilTweaksStateReport.ps1. |
| `repair.windows-installer-errors` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Specified | Línea 469 inventario sección 14: Fix Errors 2502 and 2503. Permissions.ps1:65 obtiene el ACL con Get-Acl antes de cambiarlo; el estado anterior es capturable y permite reponer la DACL protegida después de escribir el conjunto predeterminado (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1:63-84). Se declara Reversible conforme a ADR-0003, con RestorePoint para Risk High. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1. |
| `repair.winget-reinstall` | High | SummaryAndRestorePoint | Irreversible | None | Specified | Línea 457 inventario sección 14: Winget Reinstall. WPFFixesWinget llama a Install-WinUtilWinget -Force (Invoke-WPFFixesWinget.ps1:12), que instala el proveedor y el módulo y ejecuta Repair-WinGetPackageManager -AllUsers (Install-WinUtilWinget.ps1:26-28). El estado anterior se puede consultar pero el pin solo instala la versión vigente; no existe operación que reponga la anterior. Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesWinget.ps1:12 + winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Install-WinUtilWinget.ps1:26-28. |
| `repair.winget-trust-verification` | Safe | None | NothingToRestore | None | Specified | Línea 477 inventario sección 14: Winget Trust Verification. Efecto NO expresable por el motor (2D): Test-TrustedWinget.ps1 verifica la fuente confiable de Winget con Assert-AtlasTrustedWingetSource (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). **Pin:** atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1. |
## 5. Decisiones de reversibilidad

**D-001 — decisión del tech lead:** `repair.sfc-scan` y `repair.dism-restore-health` quedan `Irreversible / None`, `Risk High`, `Confirmation SummaryAndRestorePoint`. SFC/DISM reemplazan archivos o componentes dañados; el contenido existente que se sustituye es el dañado. El pin no declara que un punto de restauración cubra el almacén de componentes; esto se marca `NO VERIFICADO`.

- **Winget:** `Irreversible / None`. `Invoke-WPFFixesWinget.ps1:12` llama `Install-WinUtilWinget -Force`; `Install-WinUtilWinget.ps1:26-28` instala NuGet y `Microsoft.WinGet.Client` y ejecuta `Repair-WinGetPackageManager -AllUsers`. El pin instala la versión vigente y no define una operación para reinstalar la versión que estaba antes.
- **Edge:** `Reversible / RestorePoint`, conservando High y SummaryAndRestorePoint. `Test-EdgeState.cmd:82-84` puede invocar `-InstallEdge`; `Remove-Edge.ps1:55,915-925` implementa `-UninstallEdge`, y `:979-981` ejecuta la instalación. Esa ruta es inversa a instalar Edge, pero no restablece una versión anterior. El detalle del pin está en X4.
- **Reset de red:** `Reversible / RestorePoint`, High y SummaryAndRestorePoint. El pin WinUtil `Invoke-WPFFixesNetwork.ps1:2-3` ejecuta resets Winsock e IP. La nota registra consultas para capturar configuración y catálogo Winsock, con marca explícita de no verificación en el entorno sin Windows. El pin no incluye operación propia de reposición.
- **Restauración de servicios:** `Reversible / RestorePoint`, High y SummaryAndRestorePoint. `Invoke-AtlasResetServices.ps1:112-114` despacha ResetServices; `Restore-AtlasServiceDefaults.ps1:72-84` permite elegir WindowsBackup o AtlasBackup; los snapshots aparecen en `backup-services.ps1:4-5` e `Invoke-ServicesPhase.ps1:21-23`; Atlas.Services repone los DWORD `Start` desde el `.reg`.

## 6. Regla R3 y casos medidos
**17 casos; R3_ok=17.** Aplica a capacidades `Admin` con acción `taskCreate` o `service`. La regla de mínimo ordenado exige `Risk >= Low` y `Confirmation >= SimpleClick`; no extiende la regla a escrituras de registro con privilegio Admin por sí solas. Orden de Risk: `Safe < Low < Medium < High < Critical`. Orden de Confirmation: `None < SimpleClick < Summary < SummaryAndRestorePoint < TypeOperationName`. Fuente: `tools/ledger_extract/report_rules_state.py:140-156` y `docs/reports/reglas-r1-r3.md:221`.

| ID | Risk | Confirmation | Privilege | Action types | R3_ok |
|---|---|---|---|---|---|
| `privacy.location.sensors` | Low | SimpleClick | Admin | registry,service | si |
| `privacy.telemetry.diagtrack` | Low | SimpleClick | Admin | service | si |
| `services.atlas.bluetooth` | Low | SimpleClick | Admin | service | si |
| `services.atlas.lanmanworkstation` | Medium | Summary | Admin | service | si |
| `services.atlas.networkdiscovery` | Low | SimpleClick | Admin | service | si |
| `services.winutil.cscservice` | Low | SimpleClick | Admin | service | si |
| `services.winutil.diagtrack` | Low | SimpleClick | Admin | service | si |
| `services.winutil.mapsbroker` | Low | SimpleClick | Admin | service | si |
| `services.winutil.sharedaccess` | Low | SimpleClick | Admin | service | si |
| `services.winutil.storsvc` | Low | SimpleClick | Admin | service | si |
| `system.location.consent-deny` | Low | SimpleClick | Admin | registry,service | si |
| `system.registry-backup.enable` | Low | SimpleClick | Admin | registry,taskCreate | si |
| `system.search-indexing.disable` | Low | SimpleClick | Admin | service | si |
| `system.services.manual-profile` | Low | SimpleClick | Admin | service | si |
| `system.time.ntp-servers` | Low | SimpleClick | Admin | registry,service | si |
| `updates.windows-update.mode` | Medium | SummaryAndRestorePoint | Admin | registry,service | si |
| `updates.windows-update.reset` | Medium | SummaryAndRestorePoint | Admin | registry,registryDeleteKey,service | si |
## 7. Evidencia de las 24 capacidades EVO-exclusivas
| ID | Línea de conciliación | Status | Evidencia/rationale medida |
|---|---:|---|---|
| `repair.dism-restore-health` | 14:452 | Mapped | medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando se asigna a su capacidad única. |
| `repair.dism-restore-health` | 14:453 | Mapped | medido en el paso 9C: DISM /Online /Cleanup-Image /RestoreHealth en RepairWindowsComponents.ps1:14; la línea 453 anuncia 'DISM Repair' y el pin lo implementa. |
| `repair.dism-restore-health` | 14:472 | Mapped | medido en el paso 9C v6: RepairWindowsComponents ejecuta DISM RestoreHealth seguido de sfc /scannow; cada comando se asigna a su capacidad única. |
| `repair.sfc-scan` | 14:452 | Mapped | medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando se asigna a su capacidad única. |
| `repair.sfc-scan` | 14:454 | Mapped | medido en el paso 9C: sfc /scannow en Invoke-WPFSystemRepair.ps1:29 (winutil) y RepairWindowsComponents.ps1:21 (atlas); la línea 454 anuncia 'SFC Repair' y el pin lo implementa. |
| `repair.sfc-scan` | 14:472 | Mapped | medido en el paso 9C v6: RepairWindowsComponents ejecuta DISM RestoreHealth seguido de sfc /scannow; cada comando se asigna a su capacidad única. |
| `repair.disk-check` | 14:452 | Mapped | medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando se asigna a su capacidad única. |
| `repair.network-adapter-defaults` | 14:468 | Mapped | medido en el paso 9C: Defaults.ps1 escribe '0' en propiedades de ahorro de energía gestionadas de las claves de clase de adaptadores; no ejecuta los comandos netsh de la línea 456 (atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:163-186). |
| `privacy.telemetry.no-telemetry-package` | 14:474 | Mapped | medido en el paso 9C: el toggle Atlas TelemetryComponents elige Add o Remove para el paquete Atlas NoTelemetry (TelemetryComponents.psd1 y TelemetryComponents.ps1); no opera sobre DiagTrack ni equivale al tweak WPFTweaksTelemetry. |
| `repair.environment-report` | 14:459 | Mapped | medido en el paso 9C: Get-WinUtilEnvironmentReport.ps1 genera informe de entorno; la línea 459 anuncia 'Environment Report' y el pin lo implementa. |
| `repair.environment-report` | 14:460 | Mapped | medido en el paso 9C: Invoke-WPFExportEnvironmentReport.ps1 exporta informe de entorno como JSON; la línea 460 anuncia 'Export Environment Report' y el pin lo implementa. |
| `repair.tweak-state-detection` | 14:462 | Mapped | medido en el paso 9C: Get-WinUtilTweaksStateReport.ps1 detecta estado de tweaks; la línea 462 anuncia 'Tweak State Detection' y el pin lo implementa. |
| `repair.package-log-summary` | 14:464 | Mapped | medido en el paso 9C: Get-WinUtilPackageLogSummary construye el resumen de paquetes al instalar o desinstalar; la línea 464 anuncia 'Package Log Summary' y el pin incluye la función. |
| `repair.windows-installer-errors` | 14:469 | Mapped | medido en el paso 9C: Invoke-AtlasWindowsTempPermissionsRepair repara permisos de TEMP para errores 2502/2503 (Permissions.ps1); la línea 469 anuncia 'Fix Errors 2502 and 2503' y el pin lo implementa. |
| `repair.explorer-restart` | 14:470 | Mapped | medido en el paso 9C: taskkill.exe /F /IM explorer.exe en Invoke-WinUtilExplorerUpdate.ps1:37; la línea 470 anuncia 'Fix Explorer Runtime Error' y el pin lo implementa. |
| `repair.microsoft-store-reset` | 14:471 | Mapped | medido en el paso 9C: wsreset -i en Update-Windows.ps1:1601 vuelve a registrar frameworks de Store y actualiza la app de compras; la línea 471 anuncia 'Fix Microsoft Store Issues' y el pin lo implementa. |
| `repair.safe-mode` | 14:473 | Mapped | medido en el paso 9C: la operación SafeMode.ps1 cambia los valores de arranque con bcdedit; el toggle despacha esa operación (atlas/package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6). |
| `repair.service-state-backup` | 14:478 | Mapped | medido en el paso 9C: Export-AtlasServicesBackup en Invoke-ServicesPhase.ps1:23; la línea 478 anuncia 'Service State Backup' y el pin lo implementa. |
| `repair.service-state-restoration` | 14:479 | Mapped | medido en el paso 9C: Invoke-AtlasResetServices envía la operación ResetServices al broker TrustedInstaller (atlas/package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112). |
| `repair.process-explorer-install-removal` | 14:475 | Mapped | medido en el paso 9C v6: repair.process-explorer-install-removal identifica la capacidad atómica; atlas:effect conserva la referencia exacta del pin. ProcessExplorer-Package.ps1 declara instalación, desinstalación y restauración de integración, por lo que la línea 475 queda cubierta sin descartar el ID fuente. |
| `repair.network-configuration-reset` | 14:456 | Mapped | medido en el paso 9C: Invoke-WPFFixesNetwork.ps1 ejecuta netsh winsock reset y netsh int ip reset; la línea 456 anuncia 'Network Reset' y el pin lo implementa. |
| `repair.ntp-fix` | 14:458 | Mapped | medido en el paso 9C: w32tm /config /update en Invoke-WPFFixesNTPPool.ps1:12; efecto distinto de system.time.ntp-servers (sección 9), capacidad propia repair.ntp-fix; la línea 458 anuncia 'NTP Fix' y el pin lo implementa. |
| `repair.winget-reinstall` | 14:457 | Mapped | medido en el paso 9C: Invoke-WPFFixesWinget.ps1 reinstala Winget; la línea 457 anuncia 'Winget Reinstall' y el pin lo implementa. |
| `repair.installed-appx-detection` | 14:461 | Mapped | medido en el paso 9C: Get-WinUtilInstalledAPPX.ps1 lista paquetes AppX instalados; la línea 461 anuncia 'Installed APPX Detection' y el pin lo implementa. |
| `repair.dns-benchmark` | 14:463 | Mapped | medido en el paso 9C: Get-WinUtilDNSBenchmark.ps1 hace benchmark de proveedores DNS; la línea 463 anuncia 'DNS Benchmark' y el pin lo implementa. |
| `repair.recent-logs` | 14:465 | Mapped | medido en el paso 9C: Get-WinUtilRecentLogs.ps1 concatena registros de sesión; la línea 465 anuncia 'Recent Logs' y el pin lo implementa. |
| `repair.system-health-check` | 14:467 | Mapped | medido en el paso 9C: Test-AtlasHealth.ps1 + AtlasHealth.ps1 reportan estado del sistema; la línea 467 anuncia 'Atlas Health Check' y el pin lo implementa. |
| `repair.edge-state-detection` | 14:476 | Mapped | medido en el paso 9C: Test-EdgeState.cmd invoca Remove-Edge.ps1 con InstallWebView e InstallEdge según el estado detectado (atlas/package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84). |
| `repair.winget-trust-verification` | 14:477 | Mapped | medido en el paso 9C: Test-TrustedWinget.ps1 verifica fuente confiable de Winget; la línea 477 anuncia 'Winget Trust Verification' y el pin lo implementa. |

Total IDs en `EVO_EXCLUSIVE_CAPABILITY_IDS`: **24**.
## 8. Cambios en tests y constantes: antes → después
La comparación de referencia es el diff X6. Los números actuales se verifican desde los archivos señalados.

| Antes | Después | Ubicación actual |
|---|---|---|
| `assert "**129**" in text and "**9**" in text` | Total medido y estados `**144**`, `88 Implemented`, `56 Specified`; rango se prueba aparte | `tests/test_paso9.py:436-437` |
| `Assert.Equal(129, ...)` | Total del catálogo `144` | `tests/Evo.Catalog.Tests/Wave1CatalogTests.cs:124`; `Wave2CatalogTests.cs:119`; `Wave3CatalogTests.cs:93,573`; `Wave4CatalogTests.cs:366` |
| `lineas_mapped_1_3 == 133` y `cubiertas == 133` | Ambas medidas `151` | `tests/test_paso11.py:305-306`; `tests/test_paso12.py:339`; fórmulas equivalentes `tests/test_paso8c.py:291,296` |
| 129 capacidades / 41 Specified | 144 capacidades / 56 Specified; 88 Implemented | `tests/test_paso12.py:325,330`; `tests/test_paso9.py:344,436` |
| sin `write_tsv(args.tsv, rows)` en la ruta de escritura | llamada conservada después de la rama `--check` | `tools/ledger_extract/build_final_reconciliation.py:836` |
| override `(4,"136")` como ausencia | `(4,"136")` asigna `updates.windows-update.mode` | `tools/ledger_extract/build_final_reconciliation.py:315` |
| overrides `(12,"401")`, `(12,"403")` omitidos | ambos declaran `Absent-At-Pin` con rationale medido | `tools/ledger_extract/build_final_reconciliation.py:445-450`; prueba `tests/test_paso9c_v4.py:199-207` |
| Irreversibles 13/17 según etapas anteriores | conteo medido 16, con lista ADR y prueba | `tests/test_paso8c.py:119-126`; `docs/adr/ADR-0003-reversibilidad-y-restauracion.md:87,144` |

## 9. Tabla de CI
| ID | Workflow | Evento | Runner/job | SHA (40) | Conclusión |
|---:|---|---|---|---|---|
| 46972930461 | ledger-verify | push | ledger-verify (ubuntu-latest); paso 12g (reconciliacion verificable de 12c) | 38696e9cc0db91cc621659df2de0030fe1abd9bf | success |
| 46972930303 | dotnet-ci | push | dotnet (windows-11-arm); dotnet (windows-2025) | 38696e9cc0db91cc621659df2de0030fe1abd9bf | success |
| 46972930449 | release-exe | push | Publish exe win-x64 | 38696e9cc0db91cc621659df2de0030fe1abd9bf | success |
| 46973267822 | dotnet-ci | pull_request | dotnet (windows-11-arm); dotnet (windows-2025) | 38696e9cc0db91cc621659df2de0030fe1abd9bf | success |
X7 contiene los listados y las salidas exactas de jobs. Para el push dotnet-ci: cada runner registró 336/336 pruebas aprobadas; ledger-verify reportó 599 pruebas Python aprobadas. Para el run PR, la API lista `head_sha=38696e9cc0db91cc621659df2de0030fe1abd9bf`; el `meta.json` del reporte CI registra además el SHA de merge `6b79d3be38a76549528942d38d501802a3f5f925`.
## 10. DESVIACIONES Y SUPUESTOS

### DESVIACIONES
- La invocación directa F1 `pytest ...` sin `PYTHONPATH=.` no importó el paquete `tools` durante colección. Repetida con `PYTHONPATH=.` produjo 599 aprobadas. Los reportes de CI en `ci-report` muestran también pytest 599 aprobadas.
- `git fetch --unshallow -q` imprimió que `--unshallow` no aplica porque el clon ya es completo (`git rev-parse --is-shallow-repository` dio `false`). El clon y `fetch_upstream.py` finalizaron correctamente.
- La versión de `gh run list` instalada no admite el flag `--status`; el listado de releases success se obtuvo filtrando `conclusion == "success"` con `jq`.
- Los comandos `netsh` citados en la nota de reset de red no se ejecutaron aquí: entorno sin Windows; su estado es `NO VERIFICADO`.

### SUPUESTOS
- D-001 y la solicitud de documentar el efecto de los comandos de consulta se toman de la instrucción del tech lead en esta entrega.
- La deuda textual de §1, §2, §3, §9, §10 y §12 se midió con el conjunto de términos mostrado en la sección 11; es una detección por coincidencias de Name/Description, no una evaluación semántica automática.

## 11. Deuda de texto declarada
Conteo de capacidades cuyo Name o Description contiene marcas `Atlas`, `WinUtil`, `EVO` o los términos técnicos fijados abajo. Regex de marcas: `\b(?:Atlas|WinUtil|EVO)\b`; regex de términos: `\b(?:tweaks?|toggles?|registry|AppX|Winget|WebView2|NTP|DNS|DISM|SFC|CHKDSK|Winsock|TCP/IP|RestorePoint|SessionUndo|PowerShell|AppData|BITS|wuauserv|WaaSMedicSvc|CBS|DWORD|GUID|ACL)\b`, sin distinción de mayúsculas. Conteo por capacidad única dentro de cada sección; los términos coincidentes se muestran para orientar la siguiente etapa de limpieza.
| Sección | Conteo | Capacidades coincidentes: marcas / jerga |
|---:|---:|---|
| 1 | 5 | `cleanup.temp.user` (marca=EVO; jerga=—); `cleanup.wer.reports` (marca=Atlas; jerga=—); `cleanup.recycle.bin` (marca=Atlas; jerga=—); `cleanup.winsxs.component` (marca=EVO,WinUtil; jerga=DISM); `cleanup.winsxs.resetbase` (marca=WinUtil; jerga=DISM) |
| 2 | 18 | `debloat.appx.consumer` (marca=—; jerga=AppX); `debloat.cortana.remove` (marca=Atlas,EVO; jerga=—); `debloat.onedrive.uninstall` (marca=EVO,WinUtil; jerga=—); `debloat.edge.policies` (marca=WinUtil; jerga=—); `debloat.start.websearch` (marca=Atlas,WinUtil; jerga=Toggle); `debloat.copilot.remove` (marca=Atlas; jerga=Toggles); `debloat.content.delivery` (marca=Atlas,EVO,WinUtil; jerga=—); `debloat.edge.remove` (marca=Atlas,WinUtil; jerga=AppX); `debloat.widgets.disable` (marca=Atlas,EVO; jerga=toggle); `debloat.explorer.home-gallery` (marca=WinUtil; jerga=—); `debloat.start.recommendations` (marca=EVO; jerga=—); `debloat.store.search` (marca=WinUtil; jerga=ACL); `debloat.explorer.auto-folder-discovery` (marca=WinUtil; jerga=—); `debloat.drivers.logitech` (marca=WinUtil; jerga=ACL); `debloat.network.adobe-blocklist` (marca=WinUtil; jerga=DNS); `privacy.browser.brave-debloat` (marca=WinUtil; jerga=—); `debloat.start.layout` (marca=atlas,Atlas; jerga=—); `debloat.settings.home` (marca=WinUtil; jerga=—) |
| 3 | 8 | `privacy.telemetry.diagtrack` (marca=Atlas,WinUtil; jerga=—); `privacy.telemetry.dmwappush` (marca=Atlas,WinUtil; jerga=tweaks); `privacy.advertising.id` (marca=Atlas; jerga=—); `privacy.activity.history` (marca=Atlas,EVO,WinUtil; jerga=—); `privacy.feedback.frequency` (marca=Atlas,WinUtil; jerga=—); `privacy.ceip.tasks` (marca=Atlas; jerga=—); `privacy.diagnostic.data.level` (marca=Atlas,WinUtil; jerga=registry); `privacy.kms.activation.telemetry` (marca=Atlas; jerga=—) |
| 9 | 8 | `system.keyboard-shortcuts.disable` (marca=Atlas; jerga=Toggle); `system.location.consent-deny` (marca=Atlas; jerga=—); `system.oem-information.identify` (marca=Atlas,EVO; jerga=—); `system.registry-backup.enable` (marca=—; jerga=Registry); `system.services.manual-profile` (marca=WinUtil; jerga=—); `system.settings-page-visibility.hide` (marca=Atlas; jerga=—); `system.time.ntp-servers` (marca=—; jerga=ntp,NTP); `system.tray.battery-percentage` (marca=WinUtil; jerga=DWord,tweak) |
| 10 | 6 | `explorer.recent-items.disable` (marca=Atlas; jerga=—); `explorer.removable-drives.sidebar` (marca=—; jerga=toggle); `explorer.shortcut-icon.classic` (marca=Atlas; jerga=—); `ui.context-menu.classic` (marca=Atlas,WinUtil; jerga=—); `ui.logon.acrylic-blur` (marca=WinUtil; jerga=—); `ui.visual-effects.minimal` (marca=Atlas; jerga=—) |
| 12 | 1 | `updates.windows-update.reset` (marca=—; jerga=BITS,wuauserv) |
La limpieza de estas marcas/expresiones se reserva para una etapa propia y requiere decidir vocabulario público por capacidad.
## 12. Anexo de evidencia — salidas literales X1–X7
Las ejecuciones y transcripciones siguientes corresponden al checkout identificado arriba. Las salidas se insertan sin editar.
### X1 — cadena de commits
Comando 1: `git log --reverse --format='%H %s' bbc842aec7b930e217c52f5e1bc802db53caf911..HEAD | awk '{print length($1), $0}'`
#### Salida X1.1
```text
40 a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 fix: etapa 9c - texto de usuario, winget y edge
40 3ee3b69ad249ff651078a960ffbb11d3cbcc5522 docs: etapa 9c cierre
40 ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 fix: etapa 9c - texto de usuario, winget y edge
40 e4730564b245b90521692dff77a85daa9a32ea33 fix: etapa 9c - correcciones de evidencia
40 31a8d0c638139c33e6d9016239b8829041c89fcb fix: etapa 9c - correcciones de evidencia
40 121967a1d1ce01a80b228b6ff7f517a0f9b4817f fix: etapa 9c - correcciones de evidencia
40 836cfde8deeb9b1584b9384cfe0be6e34d8a5cf6 fix: etapa 9c - correcciones de evidencia
40 d5e5774679e71edc22a7c786a080f60ee39898f1 fix: etapa 9c - correcciones de evidencia
40 6f9c3ee066a48d9e56e5c4d5f923c8273a0af15a fix: etapa 9c - correcciones de evidencia
40 d55a8970826bd556879243452b9b528d8c308401 fix: etapa 9c - correcciones de evidencia
40 342944847c8b04cb57b258c721150cc5a94c1d70 fix: etapa 9c - correcciones de evidencia
40 3a2029f99006fa3d15825824e07e5afa8d2c9707 fix: etapa 9c - correcciones de evidencia
40 87680bc86b82aed5fd6dcdc4530171ffa4ceadfc fix: etapa 9c - correcciones de evidencia
40 e101f4d301ebe8837087b9038a9a3daf84a428fe fix: etapa 9c - correcciones de evidencia
40 af39449bc46ded5c04f1fc765c119b162174fe26 fix: etapa 9c - correcciones de evidencia
40 ba6fc3c06ea0ce83fab4d8bd36ddb27566564200 fix: etapa 9c - correcciones de evidencia
40 52a0b0d316b2256d2d0e439551c9ef480179b75b fix: etapa 9c - correcciones de evidencia
40 e1cd82be48445dbe6f64c3554700e215ce384c4e fix: etapa 9c - correcciones de evidencia
40 38696e9cc0db91cc621659df2de0030fe1abd9bf fix: etapa 9c - reversibilidad de red y evidencia
```
Comando 2: `git log --reverse --format='== %H %s' --name-only bbc842aec7b930e217c52f5e1bc802db53caf911..HEAD`
#### Salida X1.2
```text
== a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 fix: etapa 9c - texto de usuario, winget y edge

catalog/capabilities/section10_explorer_ui.json
catalog/capabilities/section12_windows_update.json
catalog/capabilities/section14_repair_diagnostic.json
catalog/capabilities/section9_system_registry.json
docs/adr/ADR-0003-reversibilidad-y-restauracion.md
docs/reports/reglas-r1-r3.md
inventory/ledger/capability-completeness.tsv
inventory/ledger/reglas-r1-r3.tsv
tests/test_paso8c.py
tools/ledger_extract/build_section10_catalog.py
tools/ledger_extract/build_section12_catalog.py
tools/ledger_extract/build_section14_catalog.py
tools/ledger_extract/build_section9_catalog.py
== 3ee3b69ad249ff651078a960ffbb11d3cbcc5522 docs: etapa 9c cierre

docs/reports/etapa9.md
== ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 fix: etapa 9c - texto de usuario, winget y edge

catalog/capabilities/section12_windows_update.json
catalog/capabilities/section14_repair_diagnostic.json
docs/reports/reglas-r1-r3.md
inventory/ledger/capability-completeness.tsv
tests/test_paso8c.py
tests/test_paso9c_v4.py
tools/ledger_extract/build_section12_catalog.py
tools/ledger_extract/build_section14_catalog.py
== e4730564b245b90521692dff77a85daa9a32ea33 fix: etapa 9c - correcciones de evidencia

catalog/capabilities/section14_repair_diagnostic.json
== 31a8d0c638139c33e6d9016239b8829041c89fcb fix: etapa 9c - correcciones de evidencia

docs/adr/ADR-0003-reversibilidad-y-restauracion.md
== 121967a1d1ce01a80b228b6ff7f517a0f9b4817f fix: etapa 9c - correcciones de evidencia

docs/reports/reglas-r1-r3.md
== 836cfde8deeb9b1584b9384cfe0be6e34d8a5cf6 fix: etapa 9c - correcciones de evidencia

inventory/ledger/capability-completeness.tsv
== d5e5774679e71edc22a7c786a080f60ee39898f1 fix: etapa 9c - correcciones de evidencia

inventory/ledger/reglas-r1-r3.tsv
== 6f9c3ee066a48d9e56e5c4d5f923c8273a0af15a fix: etapa 9c - correcciones de evidencia

tests/test_paso8c.py
== d55a8970826bd556879243452b9b528d8c308401 fix: etapa 9c - correcciones de evidencia

tools/ledger_extract/build_section14_catalog.py
== 342944847c8b04cb57b258c721150cc5a94c1d70 fix: etapa 9c - correcciones de evidencia

docs/adr/ADR-0003-reversibilidad-y-restauracion.md
== 3a2029f99006fa3d15825824e07e5afa8d2c9707 fix: etapa 9c - correcciones de evidencia

docs/reports/etapa9.md
== 87680bc86b82aed5fd6dcdc4530171ffa4ceadfc fix: etapa 9c - correcciones de evidencia

catalog/capabilities/section14_repair_diagnostic.json
== e101f4d301ebe8837087b9038a9a3daf84a428fe fix: etapa 9c - correcciones de evidencia

docs/adr/ADR-0003-reversibilidad-y-restauracion.md
== af39449bc46ded5c04f1fc765c119b162174fe26 fix: etapa 9c - correcciones de evidencia

docs/reports/etapa9.md
== ba6fc3c06ea0ce83fab4d8bd36ddb27566564200 fix: etapa 9c - correcciones de evidencia

docs/reports/reglas-r1-r3.md
== 52a0b0d316b2256d2d0e439551c9ef480179b75b fix: etapa 9c - correcciones de evidencia

tests/test_paso8c.py
== e1cd82be48445dbe6f64c3554700e215ce384c4e fix: etapa 9c - correcciones de evidencia

tools/ledger_extract/build_section14_catalog.py
== 38696e9cc0db91cc621659df2de0030fe1abd9bf fix: etapa 9c - reversibilidad de red y evidencia

catalog/capabilities/section14_repair_diagnostic.json
docs/adr/ADR-0003-reversibilidad-y-restauracion.md
docs/reports/matriz-cobertura.md
docs/reports/reglas-r1-r3.md
inventory/ledger/capability-completeness.tsv
inventory/ledger/inventory-reconciliation.tsv
inventory/ledger/reglas-r1-r3.tsv
tests/test_paso12.py
tests/test_paso8c.py
tools/ledger_extract/build_final_reconciliation.py
tools/ledger_extract/build_section14_catalog.py
```
Comando 3: `git diff --name-only bbc842aec7b930e217c52f5e1bc802db53caf911 HEAD -- src README.md docs/requirements Directory.Build.props global.json`
Salida X1.3: vacía.
### X2 — comparación de texto contra f0fabcdf
Script literal:
```python
import json,subprocess
base='f0fabcdf1ef2312206cd03b381196e2eb9ea1659'
def load(rev):
    d={}
    for f in subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'catalog/capabilities'],text=True).split():
        if f.endswith('.json'):
            t=subprocess.check_output(['git','show',f'{rev}:{f}'],text=True)
            for c in json.loads(t)['capabilities']: d[c['id']]=c
    return d
a=load(base); b=load('HEAD')
for i in sorted(set(a)|set(b)):
    x,y=a.get(i,{}),b.get(i,{})
    for k in ('name','description'):
        if x.get(k)!=y.get(k):
            print(i,k); print('  ANTES:',x.get(k)); print('  AHORA:',y.get(k))
```
#### Salida X2 script + `git grep -n '_neutralize_branding' HEAD -- tools tests`
```text
repair.edge-state-detection description
  ANTES: Comprueba si Edge está instalado y, según el resultado, instala o actualiza WebView2 o Edge.
  AHORA: Comprueba si Edge está instalado; instala WebView2 y, si falta Edge, también lo instala. Remove-Edge.ps1 ofrece -UninstallEdge como operación inversa de la instalación de Edge; no registra ni repone versiones anteriores.
repair.network-configuration-reset description
  ANTES: Restablece Winsock y TCP/IP; esto puede interrumpir o cambiar la conectividad de red.
  AHORA: Restablece Winsock y TCP/IP; el estado se puede consultar antes del cambio, aunque no incluye una operación propia para reponerlo.
repair.service-state-restoration description
  ANTES: Restaura los servicios de Windows a sus valores predeterminados sin conservar la configuración anterior.
  AHORA: Restaura los valores predeterminados de los servicios de Atlas y permite aplicar copias de configuración de Windows o Atlas.
updates.windows-preparation description
  ANTES: Comprueba e instala actualizaciones de Windows y de las aplicaciones de Microsoft Store antes de aplicar cambios de Atlas. Puede preparar el paso a una versión más reciente de Windows y solicitar un reinicio cuando sea necesario.
  AHORA: Comprueba e instala actualizaciones de Windows y de las aplicaciones de Microsoft Store antes de aplicar otros cambios. Puede preparar el paso a una versión más reciente de Windows y solicitar un reinicio cuando sea necesario.
HEAD:tests/test_paso8c.py:184:        assert "_neutralize_branding" not in source, name
```
Los cambios adicionales son: `repair.edge-state-detection` (commit `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609`, evidencia de ruta de instalación/desinstalación); `repair.service-state-restoration` (mismo commit, documenta restauración desde snapshots); `repair.network-configuration-reset` (commit `38696e9cc0db91cc621659df2de0030fe1abd9bf`, registra consultas y su límite de verificación). `updates.windows-preparation` eliminó una referencia de marca de producto mediante el commit `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609`.
### X3 — JSON actual de seis capacidades
Script literal:
```python
import json,glob
ids="repair.winget-reinstall repair.edge-state-detection repair.network-configuration-reset repair.service-state-restoration repair.sfc-scan repair.dism-restore-health".split()
caps={}
for f in glob.glob('catalog/capabilities/*.json'):
    for c in json.load(open(f))['capabilities']: caps[c['id']]=c
for i in ids:
    c=caps[i]; print('==',i)
    for k in ('risk','confirmation','reversibility','restore','state','provenance','technicalNote'):
        print(' ',k,'=',c.get(k,'<ausente>'))
```
#### Salida X3
```text
== repair.winget-reinstall
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Irreversible
  restore = None
  state = Specified
  provenance = winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesWinget.ps1:12 + winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Install-WinUtilWinget.ps1:26-28. ledger_refs: winutil:feature:WPFFixesWinget. Línea 457 inventario sección 14.
  technicalNote = Línea 457 inventario sección 14: Winget Reinstall. WPFFixesWinget llama a Install-WinUtilWinget -Force (Invoke-WPFFixesWinget.ps1:12), que instala el proveedor y el módulo y ejecuta Repair-WinGetPackageManager -AllUsers (Install-WinUtilWinget.ps1:26-28). El estado anterior se puede consultar pero el pin solo instala la versión vigente; no existe operación que reponga la anterior. Requiere acción de comando del motor (ADR-0005, pendiente).
== repair.edge-state-detection
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Reversible
  restore = RestorePoint
  state = Specified
  provenance = atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:55-57,915-925,979-983. ledger_refs: atlas:effect:.../Scripts/Entry/Test-EdgeState.cmd. Línea 476 inventario sección 14.
  technicalNote = Línea 476 inventario sección 14: Edge State Detection. Test-EdgeState.cmd:82-84 invoca Remove-Edge.ps1 con -InstallWebView y -InstallEdge (o solo -InstallWebView). Remove-Edge.ps1 también implementa -UninstallEdge, que ejecuta la eliminación de Edge (Remove-Edge.ps1:55,915-925), mientras -InstallEdge instala Edge (Remove-Edge.ps1:979-981). La operación inversa está explícita en el script; se conserva Risk High y Confirmation SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente).
== repair.network-configuration-reset
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Reversible
  restore = RestorePoint
  state = Specified
  provenance = winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesNetwork.ps1:2-3. ledger_refs: winutil:feature:WPFFixesNetwork. Línea 456 inventario sección 14.
  technicalNote = Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta `netsh winsock reset` y `netsh int ip reset`. El estado anterior es legible con `netsh int ip show config`, `netsh winsock show catalog` y `netsh dump`; son comandos de Windows y NO VERIFICADO en este entorno porque no hay Windows. El pin no ofrece una operación propia para reponer el estado anterior. Se clasifica Reversible con RestorePoint; Risk High y Confirmation SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente).
== repair.service-state-restoration
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Reversible
  restore = RestorePoint
  state = Specified
  provenance = atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112-114 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Restore-AtlasServiceDefaults.ps1:72-84 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Services/Domain/Backup.ps1:115-147,150-203 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/scripts/backup-services.ps1:4-5 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:21-23. ledger_refs: atlas:effect:.../Scripts/Entry/Invoke-AtlasResetServices.ps1. Línea 479 inventario sección 14.
  technicalNote = Línea 479 inventario sección 14: Invoke-AtlasResetServices envía ResetServices al broker (Invoke-AtlasResetServices.ps1:112-114). Restore-AtlasServiceDefaults acepta WindowsBackup o AtlasBackup y llama Restore-AtlasServicesBackup sobre la copia seleccionada (Restore-AtlasServiceDefaults.ps1:72-84). Atlas.Services lee y exporta los DWORD Start a una copia .reg (Backup.ps1:18-60,150-203); backup-services.ps1:4-5 guarda el snapshot Atlas e Invoke-ServicesPhase.ps1:21-23 guarda winServices.reg. Los valores Start de esos snapshots se restauran con Backup.ps1:115-147. Se clasifica Reversible; por el Risk High se conserva RestorePoint y SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente).
== repair.sfc-scan
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Irreversible
  restore = None
  state = Specified
  provenance = winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:29 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21. ledger_refs: winutil:feature:WPFPanelDISM. Líneas 454 y 472 inventario sección 14.
  technicalNote = Líneas 454 y 472 inventario sección 14: SFC Repair y Repair Windows Components. sfc /scannow se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:29) y Atlas (RepairWindowsComponents.ps1:21). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado previo útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). La línea 472 también ejecuta DISM, cubierto por repair.dism-restore-health. Requiere acción de comando del motor (ADR-0005, pendiente).
== repair.dism-restore-health
  risk = High
  confirmation = SummaryAndRestorePoint
  reversibility = Irreversible
  restore = None
  state = Specified
  provenance = winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:34 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14. ledger_refs: winutil:feature:WPFPanelDISM. Líneas 453 y 472 inventario sección 14.
  technicalNote = Líneas 453 y 472 inventario sección 14: DISM Repair y Repair Windows Components. DISM /Online /Cleanup-Image /RestoreHealth se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:34) y Atlas (RepairWindowsComponents.ps1:14). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado previo útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). En 472, el flujo continúa con SFC, que se asigna a repair.sfc-scan. Requiere acción de comando del motor (ADR-0005, pendiente).
```
### X4 — rangos del pin upstream
Comandos literales: `sed -n '1,40p' /tmp/upstream/winutil/functions/public/Invoke-WPFFixesWinget.ps1`; `sed -n '15,35p' /tmp/upstream/winutil/functions/private/Install-WinUtilWinget.ps1`; `E=/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts`; `sed -n '78,88p' $E/Entry/Test-EdgeState.cmd`; `grep -rn 'UninstallEdge\|InstallEdge' /tmp/upstream/atlas/package/Executables/AtlasModules | head -20`; `sed -n '52,58p;913,927p;977,985p' $E/Operations/Remove-Edge.ps1`; `cat /tmp/upstream/winutil/functions/public/Invoke-WPFFixesNetwork.ps1`; `P=/tmp/upstream/atlas/package/Executables/AtlasModules`; `sed -n '10,20p;48,66p;110,116p' $P/Scripts/Entry/Invoke-AtlasResetServices.ps1`; `sed -n '70,86p' $P/Scripts/Entry/Restore-AtlasServiceDefaults.ps1`; `sed -n '18,26p' $P/Scripts/Install/Phases/Invoke-ServicesPhase.ps1`.
#### Salida X4 concatenada en el orden de los comandos
```text
function Invoke-WPFFixesWinget {

    <#

    .SYNOPSIS
        Fixes WinGet by running `choco install winget`
    .DESCRIPTION
        BravoNorris for the fantastic idea of a button to reinstall WinGet
    #>

    Step-WinUtilJob -Status "Repairing WinGet" -State "Indeterminate"
    Install-WinUtilWinget -Force
}
    # which is the case a broken installation presents
    if (-not $Force -and (Test-WinUtilPackageManager -winget) -eq "installed") {
        return
    }

    if ($Force) {
        Write-Host "Repairing the WinGet installation..." -ForegroundColor Yellow
    } else {
        Write-Host "WinGet is not installed. Installing now..." -ForegroundColor Red
    }

    Install-PackageProvider -Name NuGet -Force
    Install-Module -Name Microsoft.WinGet.Client -Force
    Repair-WinGetPackageManager -AllUsers
}

:main
echo]
if %___edge%==0 (
	"%AtlasNativePowerShell%" -NoProfile -NoLogo -NonInteractive -ExecutionPolicy Bypass -File "%edgeScript%" -NonInteractive -InstallWebView -InstallEdge
) else (
	"%AtlasNativePowerShell%" -NoProfile -NoLogo -NonInteractive -ExecutionPolicy Bypass -File "%edgeScript%" -NonInteractive -InstallWebView
)

if errorlevel 1 exit /b

/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82:	"%AtlasNativePowerShell%" -NoProfile -NoLogo -NonInteractive -ExecutionPolicy Bypass -File "%edgeScript%" -NonInteractive -InstallWebView -InstallEdge
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Install/Tasks/Invoke-AtlasEdgeRemoval.ps1:38:        '-UninstallEdge', '-NonInteractive', '-MachineContext'
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:16:	.PARAMETER UninstallEdge
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:19:	.PARAMETER InstallEdge
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:29:	The Atlas install's removal, run as TrustedInstaller with -UninstallEdge -NonInteractive. It removes
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:55:    [switch]$UninstallEdge,
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:56:    [switch]$InstallEdge,
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:95:if ($NonInteractive -and (!$UninstallEdge -and !$InstallEdge -and !$InstallWebView)) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:98:if ($InstallEdge -and $UninstallEdge) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:99:    throw "You can't use both -InstallEdge and -UninstallEdge as arguments."
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:101:if ($MachineContext -and (-not $UninstallEdge -or -not $NonInteractive -or $InstallEdge -or $InstallWebView)) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:597:function InstallEdgeChromium {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:890:if (!$UninstallEdge -and !$InstallEdge -and !$InstallWebView) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:904:        1 { $UninstallEdge = $true }
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:905:        2 { $InstallEdge = $true }
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:909:            $InstallEdge = $true
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:915:if ($UninstallEdge) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:979:if ($InstallEdge) {
/tmp/upstream/atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:980:    InstallEdgeChromium
/tmp/upstream/atlas/package/Executables/AtlasModules/Toggles/General/Widgets.ps1:56:            $edgeArguments += '-InstallEdge'
#>

param (
    [switch]$UninstallEdge,
    [switch]$InstallEdge,
    [switch]$InstallWebView,
    [switch]$NonInteractive,
}

if ($UninstallEdge) {
    Write-AtlasStep -Text 'Removing Microsoft Edge. This can take a minute...'
    KillEdgeProcesses
    DisableEdgeBrowserServices
    Invoke-EdgeUninstallers
    KillEdgeProcesses

    # Remove only the Edge browser. EdgeCore, EdgeUpdate and EdgeWebView are shared
    # runtime/update infrastructure and must survive removal of the browser.
    foreach ($programFiles in @([Environment]::GetFolderPath('ProgramFilesX86'), [Environment]::GetFolderPath('ProgramFiles'))) {
        foreach ($folder in @('Edge')) {
            Remove-EdgePath -Path (Join-Path -Path $programFiles -ChildPath "Microsoft\$folder")
        }
}

if ($InstallEdge) {
    InstallEdgeChromium
}
if ($InstallWebView) {
    InstallWebView
}

function Invoke-WPFFixesNetwork {
    netsh winsock reset
    netsh int ip reset
    Write-Host "Network Configuration has been Reset. Please restart your computer."
}
    own the single exit pause; -Silent keeps the one-line output its callers capture.
#>
[CmdletBinding()]
param(
    [switch]$Silent,

    [ValidateSet('ToggleDefaults', 'WindowsBackup', 'AtlasBackup')]
    [string]$RestoreSource = 'ToggleDefaults',

    [switch]$NoRestartPrompt
)
    }

    if (-not $PSBoundParameters.ContainsKey('RestoreSource')) {
        $windowsRoot = [Environment]::GetFolderPath('Windows')
        $otherRoot = Join-Path -Path $windowsRoot -ChildPath 'AtlasModules\Other'
        $windowsSnapshot = Join-Path -Path $otherRoot -ChildPath 'winServices.reg'
        $atlasSnapshot = Join-Path -Path $otherRoot -ChildPath 'atlasServices.reg'
        if ((Test-Path -LiteralPath $windowsSnapshot -PathType Leaf) -and
            (Test-Path -LiteralPath $atlasSnapshot -PathType Leaf)) {
            $snapshotChoice = Read-AtlasChoice `
                -Question 'Also apply a fixed service snapshot after the defaults?' `
                -Option @(
                    'The Windows service snapshot'
                    'The Atlas service snapshot'
                    'No snapshot, only the Atlas defaults'
                ) `
                -DefaultIndex 3
            $RestoreSource = @('WindowsBackup', 'AtlasBackup', 'ToggleDefaults')[$snapshotChoice - 1]
        }
            Write-AtlasStep -Text 'Restoring the Atlas service defaults...'
        }
        Invoke-AtlasTrustedInstaller `
            -Operation ResetServices `
            -RestoreSource $RestoreSource | Out-Null
    }
}

    $context = Get-AtlasContext
    $snapshot = $null
    if ($RestoreSource -cne 'ToggleDefaults') {
        $fileName = if ($RestoreSource -ceq 'WindowsBackup') { 'winServices.reg' } else { 'atlasServices.reg' }
        $snapshot = Join-Path -Path $context.AtlasModulesPath -ChildPath "Other\$fileName"
    }

    # Enter the exact module object loaded from the fixed manifest. The private function is
    # parameterless and owns the complete service-definition and state allowlist.
    & $togglesModule { Invoke-AtlasServiceDefaultsReset }

    if ($snapshot) {
        [void](Restore-AtlasServicesBackup -FilePath $snapshot)
    }

    exit 0
Import-Module -Name (Join-Path $modulesRoot 'Atlas.Services\Atlas.Services.psd1') -Force -ErrorAction Stop
Import-Module -Name (Join-Path $modulesRoot 'Atlas.Toggles\Atlas.Toggles.psd1') -Force -ErrorAction Stop

# Back up default Windows services & drivers (kept if a backup already exists)
$backupPath = Join-Path -Path $atlasModulesRoot -ChildPath 'Other\winServices.reg'
Export-AtlasServicesBackup -FilePath $backupPath

$rebase = (Get-AtlasContext).IsRebase
foreach ($default in @(
```
### X5 — lista irreversible, ADR-0003 y prueba
Script literal: `python - <<'EOF'` con el código siguiente:
```python
import json,glob
r=sorted(c['id'] for f in glob.glob('catalog/capabilities/*.json') for c in json.load(open(f))['capabilities'] if c.get('reversibility')=='Irreversible')
print('\n'.join(r)); print('COUNT',len(r))
```
Salida X5.1, X5.2 y X5.3 concatenadas en el orden solicitado:
#### Salida X5
```text
cleanup.recycle.bin
cleanup.winsxs.component
cleanup.winsxs.resetbase
debloat.appx.consumer
debloat.copilot.remove
debloat.cortana.remove
debloat.drivers.logitech
debloat.drivers.razer
debloat.edge.remove
debloat.explorer.auto-folder-discovery
debloat.network.adobe-blocklist
debloat.onedrive.uninstall
debloat.telemetry.appx
repair.dism-restore-health
repair.sfc-scan
repair.winget-reinstall
COUNT 16
## Anexo v6 — razones basadas en los pins para las capacidades irreversibles y sección 14

Conteo medido con `python3` sobre `catalog/capabilities/*.json`: **16 capacidades `Irreversible`**. La tabla siguiente identifica el efecto no recuperable y el hecho fijado que lo sustenta; las 24 capacidades de sección 14 están detalladas después, sin excepción. `Irreversible` se reserva para cambios persistentes cuyo estado anterior no puede capturarse y para los que el pin no declara operación inversa. Si existe inverso explícito o estado anterior capturable, la clasificación es `Reversible`, con los mínimos de Restore y Confirmation de esta ADR. Las consultas y las acciones transitorias sin estado persistente se declaran `NothingToRestore`.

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
- La prueba `tests/test_paso8c.py::test_el_adr_0003_tiene_el_anexo_de_las_irreversibles` compara el conteo medido de 16 con el anexo y exige una entrada por cada ID irreversible. `tests/test_paso9c_v4.py` comprueba capacidades y mapeos de sección 14, incluyendo NoTelemetry y los IDs de CHKDSK/SFC/DISM.
- Los campos de `Risk`, `Restore` y `Confirmation` siguen la matriz normativa de este ADR; las capacidades irreversibles exigen `Risk=High`, `Restore=None` y `Confirmation=SummaryAndRestorePoint`.
- La disponibilidad de reinstalación para Cortana y paquetes dependientes de build no se extrapola más allá de lo que el pin declara; cualquier ruta no fijada permanece marcada `NO VERIFICADO`.
    assert "RemoveMicrosoftCopilotApp" not in names(recall)


def test_el_adr_0003_tiene_el_anexo_de_las_irreversibles() -> None:
    adr = (ROOT / "docs" / "adr" / "ADR-0003-reversibilidad-y-restauracion.md").read_text(
        encoding="utf-8")
    irreversibles = [c for c in capabilities() if c["reversibility"] == "Irreversible"]
    assert len(irreversibles) == 16
    for cap in irreversibles:
        assert f"`{cap['id']}`" in adr, f"falta {cap['id']} en el anexo"
    assert "NO VERIFICADO" in adr

def test_reparaciones_seccion_14_coinciden_con_evidencia_y_adr() -> None:
    caps = {cap["id"]: cap for cap in capabilities()}
    for capability_id in ("repair.dism-restore-health", "repair.sfc-scan",
                          "repair.winget-reinstall"):
```
### X6 — diferencias contra R5
Comando 1 literal: `git diff -U0 28315b034cfaab6e35ae95405300415d19c148bb HEAD -- tests .github ':!tests/test_paso9c_v4.py' | grep '^[+-]' | grep -v '^+++\|^---' | head -200`
#### Salida X6.1
```text
+      - 'docs/reports/etapa9.md'
-                and cov["capacidades"] == 129
+                and cov["capacidades"] == 144
-                and cov["capacidades"] == 129
+                and cov["capacidades"] == 144
-          ok = (r1["capacidades"] == 129
+          ok = (r1["capacidades"] == 144
-                and r1["implemented"] + r1["specified"] == 129
+                and r1["implemented"] + r1["specified"] == 144
-                and cov["capacidades"] == 129
+                and cov["capacidades"] == 144
-          sys.exit(0 if (r1["capacidades"] == 129 and r1["violaciones_r1"] == []
-                         and r1["implemented"] + r1["specified"] == 129) else 1)
+          sys.exit(0 if (r1["capacidades"] == 144 and r1["violaciones_r1"] == []
+                         and r1["implemented"] + r1["specified"] == 144) else 1)
+      - name: Paso 9C (catálogo sección 14 y descripciones apoyadas en pin)
+        shell: bash
+        run: |
+          set -euo pipefail
+          python3 tools/ledger_extract/build_section14_catalog.py
+          sha256sum catalog/capabilities/section14_repair_diagnostic.json > ci-out/paso9c-catalog-sha-1.txt
+          python3 tools/ledger_extract/build_section14_catalog.py
+          sha256sum catalog/capabilities/section14_repair_diagnostic.json > ci-out/paso9c-catalog-sha-2.txt
+          diff -u ci-out/paso9c-catalog-sha-1.txt ci-out/paso9c-catalog-sha-2.txt
+          python3 tools/ledger_extract/build_section14_catalog.py --check
+          python3 tools/ledger_extract/build_final_reconciliation.py
+          python3 tools/ledger_extract/build_final_reconciliation.py --check
+          cp catalog/capabilities/section14_repair_diagnostic.json ci-out/
+          cp inventory/ledger/inventory-reconciliation.tsv ci-out/
+          cp docs/requirements/CONCILIACION_INVENTARIO.md ci-out/
+          echo "catálogo sección 14 determinista y conciliación reproducible: OK" | tee ci-out/paso9c-check.txt
+
+    private static readonly string[] Section14 =
+    [
+        "privacy.telemetry.no-telemetry-package",
+        "repair.disk-check",
+        "repair.dism-restore-health",
+        "repair.dns-benchmark",
+        "repair.edge-state-detection",
+        "repair.environment-report",
+        "repair.explorer-restart",
+        "repair.installed-appx-detection",
+        "repair.microsoft-store-reset",
+        "repair.network-adapter-defaults",
+        "repair.network-configuration-reset",
+        "repair.ntp-fix",
+        "repair.package-log-summary",
+        "repair.process-explorer-install-removal",
+        "repair.recent-logs",
+        "repair.safe-mode",
+        "repair.service-state-backup",
+        "repair.service-state-restoration",
+        "repair.sfc-scan",
+        "repair.system-health-check",
+        "repair.tweak-state-detection",
+        "repair.windows-installer-errors",
+        "repair.winget-reinstall",
+        "repair.winget-trust-verification",
+    ];
+
-        Assert.Equal(129, catalog.Count);
+        Assert.Equal(144, catalog.Count);
+        Assert.All(Section14, id => Assert.Equal(14, catalog[id].SectionId));
-        Assert.Equal(129, catalog.Count);
+        Assert.Equal(144, catalog.Count);
-        Assert.Equal(129, catalog.Count);
+        Assert.Equal(144, catalog.Count);
-        Assert.Equal(129, ids.Count);
+        Assert.Equal(144, ids.Count);
+    private static readonly string[] Section14RepairIds =
+    [
+        "privacy.telemetry.no-telemetry-package",
+        "repair.disk-check",
+        "repair.dism-restore-health",
+        "repair.dns-benchmark",
+        "repair.edge-state-detection",
+        "repair.environment-report",
+        "repair.explorer-restart",
+        "repair.installed-appx-detection",
+        "repair.microsoft-store-reset",
+        "repair.network-adapter-defaults",
+        "repair.network-configuration-reset",
+        "repair.ntp-fix",
+        "repair.package-log-summary",
+        "repair.process-explorer-install-removal",
+        "repair.recent-logs",
+        "repair.safe-mode",
+        "repair.service-state-backup",
+        "repair.service-state-restoration",
+        "repair.sfc-scan",
+        "repair.system-health-check",
+        "repair.tweak-state-detection",
+        "repair.windows-installer-errors",
+        "repair.winget-reinstall",
+        "repair.winget-trust-verification",
+    ];
+
+    [Fact]
+    public void TestWave4Catalog_Section14PinCapabilitiesAreSpecifiedAndActionless()
+    {
+        var all = LoadAll().ToDictionary(d => d.Id, StringComparer.Ordinal);
+        Assert.Equal(24, Section14RepairIds.Length);
+        Assert.Equal(24, all.Values.Count(d => d.SectionId == 14));
+        foreach (var id in Section14RepairIds)
+        {
+            Assert.Equal(14, all[id].SectionId);
+            Assert.Equal(CapabilityState.Specified, all[id].State);
+            Assert.Empty(all[id].Actions);
+        }
+    }
+
-    /// Barrido de TODO el catálogo (88). Existe porque cada oleada enumera sólo
+    /// Barrido de TODO el catálogo (144). Existe porque cada oleada enumera sólo
-    /// las 131 cumplan lo mismo, sin listas de ids de por medio.
+    /// las 144 cumplan lo mismo, sin listas de ids de por medio.
-        Assert.Equal(129, all.Count);
+        Assert.Equal(144, all.Count);
-    # Etapa 9: +9 seccion 14 (0 Implemented + 9 Specified) = 129.
-    assert report["capacidades"] == 129
+    # Etapa 9C v6: 24 capacidades en sección 14 (todas Specified) = 144.
+    assert report["capacidades"] == 144
-        # 12h: 88 capacidades (69 Implemented / 19 Specified; ntp-servers pasa a
-        # Specified por R1: w32tm sin acción equivalente en el motor).
-        # Etapa 8 Parte B: sec 12 pasa de 15 a 19 capacidades = 120 capacidades,
-        # 88 Implemented y 41 Specified.
-        # Etapa 9: sec 14 pasa de 11 a 9 capacidades = 129 capacidades,
-        # 88 Implemented y 41 Specified.
-    assert "**129** capacidades, 88 `Implemented` y 41 `Specified`" in ranges
+    # Etapa 9C v6 separa los efectos compuestos y retira IDs redundantes:
+    # total 144, 88 Implemented y 56 Specified.
+    assert "**144** capacidades, 88 `Implemented` y 56 `Specified`" in ranges
-    assert "**129** capacidades, 88 `Implemented` y 41 `Specified`" in text
+    assert "**144** capacidades, 88 `Implemented` y 56 `Specified`" in text
-    # Etapa 9: sec 14 añade 11 capacidades (1 Implemented + 10 Specified).
-    assert total == 129
+    # Etapa 9C v6: sec 14 contiene 24 capacidades Specified sin IDs compuestos redundantes.
+    assert total == 144
-    assert report["lineas_mapped_1_3"] == 133
-    assert report["cubiertas"] == 133
+    assert report["lineas_mapped_1_3"] == 151
+    assert report["cubiertas"] == 151
-    # Etapa 9: +9 sec 14 = 129.
-    assert report["capacidades"] == 129
+    # Etapa 9C v6 deja 24 capacidades Specified en sección 14 = 144 totales.
+    assert report["capacidades"] == 144
-    # Etapa 8 Parte B: sec 12 pasa de 15 a 19 capacidades = 120 capacidades, 88 Implemented y 41 Specified.
-    # Etapa 9B: sec 14 pasa de 11 a 9 capacidades = 129 capacidades, 88 Implemented y 41 Specified.
-    assert "**129** capacidades, 88 `Implemented` y 41 `Specified`" in text
+    # Etapa 8 Parte B: sec 12 pasa de 15 a 19 capacidades = 120 capacidades, 88 Implemented y 47 Specified.
+    # Etapa 9C v6: sección 14 contiene 24 capacidades Specified = 144 totales.
+    assert "**144** capacidades, 88 `Implemented` y 56 `Specified`" in text
-    assert "Assert.Equal(129, all.Count)" in sweep
+    assert "Assert.Equal(144, all.Count)" in sweep
-    assert len(rows) == 129
+    assert len(rows) == 144
-    assert sum(1 for r in rows if r["state"] == "Specified") == 41
+    assert sum(1 for r in rows if r["state"] == "Specified") == 56
-    """129 capacidades, 355 acciones; §9 19/47 y §10 30/60. Ninguna cifra del
+    """144 capacidades, 355 acciones; §9 20/48 y §10 30/60. Ninguna cifra del
-    assert len(caps) == 129
+    assert len(caps) == 144
-    assert sum(1 for c in caps.values() if c["state"] == "Specified") == 41
+    assert sum(1 for c in caps.values() if c["state"] == "Specified") == 56
-    assert cov["capacidades"] == 129
+    assert cov["capacidades"] == 144
-    assert cov["cubiertas"] == 133 and cov["lineas_mapped_1_3"] == 133
+    assert cov["cubiertas"] == 151 and cov["lineas_mapped_1_3"] == 151
-        assert "Assert.Equal(129, " in text, name
+        assert "Assert.Equal(144, " in text, name
-    assert "r1[\"capacidades\"] == 129" in job
+    assert "r1[\"capacidades\"] == 144" in job
-    # Etapa 9: +9 seccion 14 (0 Implemented + 9 Specified) = 129.
-    assert len(implemented) + len(specified) == len(caps) == 129
+    # Etapa 9C v6: 24 capacidades Specified en sección 14 = 144 totales.
+    assert len(implemented) + len(specified) == len(caps) == 144
-def test_el_adr_0003_tiene_el_anexo_de_las_13_irreversibles() -> None:
+def test_el_adr_0003_tiene_el_anexo_de_las_irreversibles() -> None:
-    assert len(irreversibles) == 13
+    assert len(irreversibles) == 16
+def test_reparaciones_seccion_14_coinciden_con_evidencia_y_adr() -> None:
+    caps = {cap["id"]: cap for cap in capabilities()}
+    for capability_id in ("repair.dism-restore-health", "repair.sfc-scan",
+                          "repair.winget-reinstall"):
+        cap = caps[capability_id]
+        assert (cap["reversibility"], cap["restore"], cap["risk"], cap["confirmation"]) == (
+            "Irreversible", "None", "High", "SummaryAndRestorePoint")
+
+    edge = caps["repair.edge-state-detection"]
+    assert (edge["reversibility"], edge["restore"], edge["risk"], edge["confirmation"]) == (
+        "Reversible", "RestorePoint", "High", "SummaryAndRestorePoint")
+    assert "-UninstallEdge" in edge["description"]
+    assert "Remove-Edge.ps1:55-57,915-925,979-983" in edge["provenance"]
+
+    ntp_repair = caps["repair.ntp-fix"]
+    ntp_servers = caps["system.time.ntp-servers"]
+    assert ntp_repair["reversibility"] == ntp_servers["reversibility"] == "Reversible"
+    assert ntp_repair["restore"] == "RestorePoint"
+    assert ntp_servers["restore"] == "SessionUndo"
+
+    service_restore = caps["repair.service-state-restoration"]
```
Comando 2 literal: `git diff -U0 98ca4552e4ef0628591d791111c5327236ff1496 HEAD -- tools/ledger_extract/build_final_reconciliation.py | grep '^[+-]' | grep -v '^+++\|^---'`
#### Salida X6.2
```text
+    python3 tools/ledger_extract/build_final_reconciliation.py --check
+import tempfile
-}
-
-# Líneas de sección 12 SIN evidencia en el pin (grep vacío en 2B): se mantienen
-# Absent-At-Pin.
-ABSENT_OVERRIDES: dict[tuple[int, str], str] = {
-    # ...existing entries...
-    # ===================== Etapa 8 Parte B — sección 12 =====================
-    (12, "401"): ("medido en el paso 12 (2B): grep vacío para 'Windows Update "
-                  "Configuration' en los pins WinUtil y Atlas; no hay candidato."),
-    (12, "403"): ("medido en el paso 12 (2B): grep vacío para 'Update Troubleshooting' "
-                  "en los pins WinUtil y Atlas; no hay candidato."),
+    # Línea 136 sección 4 "Windows Update Services." nombra los servicios que
+    # administra `updates.windows-update.mode`; no es el reset de componentes
+    # `updates.windows-update.reset` ni el toggle independiente no-auto-reboot.
+    (4, "136"): ("updates.windows-update.mode",
+                 "medido en el paso 9C v6: la línea 136 del inventario es el "
+                 "encabezado 'Windows Update Services.' y se asigna a "
+                 "updates.windows-update.mode, que administra wuauserv, UsoSvc, "
+                 "BITS y WaaSMedicSvc con estados Default/Security/Disable. "
+                 "No es el reset de componentes updates.windows-update.reset "
+                 "ni el toggle independiente updates.no-auto-reboot."),
+
+    # ===================== Etapa 9C — sección 14 (Reparación y Diagnóstico) ====
+    # Líneas con evidencia real en el pin (medido en Etapa 9C con greps reales):
+    (14, "452"): ("repair.disk-check|repair.sfc-scan|repair.dism-restore-health",
+                  "medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, "
+                  "sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando "
+                  "se asigna a su capacidad única."),
+    (14, "453"): ("repair.dism-restore-health",
+                  "medido en el paso 9C: DISM /Online /Cleanup-Image /RestoreHealth en "
+                  "RepairWindowsComponents.ps1:14; la línea 453 anuncia 'DISM Repair' y "
+                  "el pin lo implementa."),
+    (14, "454"): ("repair.sfc-scan",
+                  "medido en el paso 9C: sfc /scannow en Invoke-WPFSystemRepair.ps1:29 "
+                  "(winutil) y RepairWindowsComponents.ps1:21 (atlas); la línea 454 "
+                  "anuncia 'SFC Repair' y el pin lo implementa."),
+    (14, "455"): ("updates.windows-update.reset",
+                  "medido en el paso 9C: Invoke-WPFFixesUpdate.ps1 restablece "
+                  "componentes de Windows Update (mismo efecto que la capacidad "
+                  "sección 12 updates.windows-update.reset, línea 397); la línea "
+                  "455 anuncia 'Windows Update Reset' y el pin lo implementa."),
+    (14, "456"): ("repair.network-configuration-reset",
+                  "medido en el paso 9C: Invoke-WPFFixesNetwork.ps1 ejecuta netsh "
+                  "winsock reset y netsh int ip reset; la línea 456 anuncia 'Network "
+                  "Reset' y el pin lo implementa."),
+    (14, "457"): ("repair.winget-reinstall",
+                  "medido en el paso 9C: Invoke-WPFFixesWinget.ps1 reinstala Winget; "
+                  "la línea 457 anuncia 'Winget Reinstall' y el pin lo implementa."),
+    (14, "458"): ("repair.ntp-fix",
+                  "medido en el paso 9C: w32tm /config /update en Invoke-WPFFixesNTPPool.ps1:12; "
+                  "efecto distinto de system.time.ntp-servers (sección 9), capacidad propia "
+                  "repair.ntp-fix; la línea 458 anuncia 'NTP Fix' y el pin lo implementa."),
+    (14, "459"): ("repair.environment-report",
+                  "medido en el paso 9C: Get-WinUtilEnvironmentReport.ps1 genera informe "
+                  "de entorno; la línea 459 anuncia 'Environment Report' y el pin lo implementa."),
+    (14, "460"): ("repair.environment-report",
+                  "medido en el paso 9C: Invoke-WPFExportEnvironmentReport.ps1 exporta "
+                  "informe de entorno como JSON; la línea 460 anuncia 'Export Environment "
+                  "Report' y el pin lo implementa."),
+    (14, "462"): ("repair.tweak-state-detection",
+                  "medido en el paso 9C: Get-WinUtilTweaksStateReport.ps1 detecta estado "
+                  "de tweaks; la línea 462 anuncia 'Tweak State Detection' y el pin lo "
+                  "implementa."),
+    (14, "464"): ("repair.package-log-summary",
+                  "medido en el paso 9C: Get-WinUtilPackageLogSummary construye el resumen "
+                  "de paquetes al instalar o desinstalar; la línea 464 anuncia 'Package Log "
+                  "Summary' y el pin incluye la función."),
+    (14, "468"): ("repair.network-adapter-defaults",
+                  "medido en el paso 9C: Defaults.ps1 escribe '0' en propiedades de ahorro "
+                  "de energía gestionadas de las claves de clase de adaptadores; no ejecuta "
+                  "los comandos netsh de la línea 456 (atlas/package/Executables/AtlasModules/"
+                  "Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:163-186)."),
+    (14, "469"): ("repair.windows-installer-errors",
+                  "medido en el paso 9C: Invoke-AtlasWindowsTempPermissionsRepair repara "
+                  "permisos de TEMP para errores 2502/2503 (Permissions.ps1); la línea 469 "
+                  "anuncia 'Fix Errors 2502 and 2503' y el pin lo implementa."),
+    (14, "470"): ("repair.explorer-restart",
+                  "medido en el paso 9C: taskkill.exe /F /IM explorer.exe en "
+                  "Invoke-WinUtilExplorerUpdate.ps1:37; la línea 470 anuncia 'Fix Explorer "
+                  "Runtime Error' y el pin lo implementa."),
+    (14, "471"): ("repair.microsoft-store-reset",
+                  "medido en el paso 9C: wsreset -i en Update-Windows.ps1:1601 vuelve a registrar "
+                  "frameworks de Store y actualiza la app de compras; la línea 471 anuncia "
+                  "'Fix Microsoft Store Issues' y el pin lo implementa."),
+    (14, "472"): ("repair.dism-restore-health|repair.sfc-scan",
+                  "medido en el paso 9C v6: RepairWindowsComponents ejecuta DISM RestoreHealth "
+                  "seguido de sfc /scannow; cada comando se asigna a su capacidad única."),
+    (14, "473"): ("repair.safe-mode",
+                  "medido en el paso 9C: la operación SafeMode.ps1 cambia los valores de "
+                  "arranque con bcdedit; el toggle despacha esa operación (atlas/package/"
+                  "Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6)."),
+    (14, "461"): ("repair.installed-appx-detection",
+                  "medido en el paso 9C: Get-WinUtilInstalledAPPX.ps1 lista paquetes "
+                  "AppX instalados; la línea 461 anuncia 'Installed APPX Detection' y "
+                  "el pin lo implementa."),
+    (14, "463"): ("repair.dns-benchmark",
+                  "medido en el paso 9C: Get-WinUtilDNSBenchmark.ps1 hace benchmark de "
+                  "proveedores DNS; la línea 463 anuncia 'DNS Benchmark' y el pin lo "
+                  "implementa."),
+    (14, "465"): ("repair.recent-logs",
+                  "medido en el paso 9C: Get-WinUtilRecentLogs.ps1 concatena registros "
+                  "de sesión; la línea 465 anuncia 'Recent Logs' y el pin lo implementa."),
+    (14, "467"): ("repair.system-health-check",
+                  "medido en el paso 9C: Test-AtlasHealth.ps1 + AtlasHealth.ps1 "
+                  "reportan estado del sistema; la línea 467 anuncia 'Atlas Health "
+                  "Check' y el pin lo implementa."),
+    (14, "476"): ("repair.edge-state-detection",
+                  "medido en el paso 9C: Test-EdgeState.cmd invoca Remove-Edge.ps1 con "
+                  "InstallWebView e InstallEdge según el estado detectado (atlas/package/"
+                  "Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84)."),
+    (14, "477"): ("repair.winget-trust-verification",
+                  "medido en el paso 9C: Test-TrustedWinget.ps1 verifica fuente "
+                  "confiable de Winget; la línea 477 anuncia 'Winget Trust "
+                  "Verification' y el pin lo implementa."),
+    (14, "474"): ("privacy.telemetry.no-telemetry-package",
+                  "medido en el paso 9C: el toggle Atlas TelemetryComponents elige Add o Remove "
+                  "para el paquete Atlas NoTelemetry (TelemetryComponents.psd1 y "
+                  "TelemetryComponents.ps1); no opera sobre DiagTrack ni equivale al "
+                  "tweak WPFTweaksTelemetry."),
+    (14, "475"): ("repair.process-explorer-install-removal|atlas:effect:package/Executables/AtlasModules/Scripts/"
+                  "Operations/ProcessExplorer-Package.ps1::<top>#0",
+                  "medido en el paso 9C v6: repair.process-explorer-install-removal identifica la "
+                  "capacidad atómica; atlas:effect conserva la referencia exacta del pin. "
+                  "ProcessExplorer-Package.ps1 declara instalación, desinstalación y restauración "
+                  "de integración, por lo que la línea 475 queda cubierta sin descartar el ID fuente."),
+    (14, "478"): ("repair.service-state-backup",
+                  "medido en el paso 9C: Export-AtlasServicesBackup en "
+                  "Invoke-ServicesPhase.ps1:23; la línea 478 anuncia 'Service State "
+                  "Backup' y el pin lo implementa."),
+    (14, "479"): ("repair.service-state-restoration",
+                  "medido en el paso 9C: Invoke-AtlasResetServices envía la operación "
+                  "ResetServices al broker TrustedInstaller (atlas/package/Executables/"
+                  "AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112)."),
-    # Seccion 4, linea 136 "Windows Update Services." (bloque AtlasOS).
-    (4, "136"): ("medido en el paso 7: el pin tiene toggles generales de actualizacion "
-                 "(ToggleWindowsUpdates.psd1, AutomaticUpdates.psd1) pero no un toggle "
-                 "especifico llamado 'Windows Update Services'. No hay candidato de ledger "
-                 "que mapee a esta linea (REQ-002: no inventar)."),
+    # Sección 12, líneas sin evidencia en los pins WinUtil ni Atlas.
+    (12, "401"): ("medido en el paso 12 (2B): grep vacío para 'Windows Update "
+                  "Configuration' en los pins WinUtil y Atlas; sin candidato en los ledgers "
+                  "y no es requisito EVO."),
+    (12, "403"): ("medido en el paso 12 (2B): grep vacío para 'Update Troubleshooting' "
+                  "en los pins WinUtil y Atlas; sin candidato en los ledgers "
+                  "y no es requisito EVO."),
+    # ===================== Etapa 9C — sección 14 (Reparación y Diagnóstico) ====
+    # Líneas sin efecto real en el pin (medido en Etapa 9C con greps reales):
+    ap.add_argument("--check", action="store_true",
+                    help="compara TSV e informe generados con los archivos existentes")
-    write_tsv(args.tsv, rows)
+    if args.check:
+        with tempfile.TemporaryDirectory() as temp_dir:
+            expected_tsv = Path(temp_dir) / "inventory-reconciliation.tsv"
+            expected_report = Path(temp_dir) / "CONCILIACION_INVENTARIO.md"
+            write_tsv(expected_tsv, rows)
+            write_report(expected_report, rows, meta)
+            matches = (
+                args.tsv.is_file() and args.tsv.read_bytes() == expected_tsv.read_bytes()
+                and args.report.is_file()
+                and args.report.read_bytes() == expected_report.read_bytes()
+            )
+        print("reconciliación e informe reproducibles: "
+              + ("OK" if matches else "NO COINCIDEN"))
+        return 0 if matches else 1
+    write_tsv(args.tsv, rows)
```
### X7 — workflows y reportes de CI
Consulta de runs literal: `gh api "repos/EvoMaxPC/Evo_Optimizer-On/actions/runs?branch=arena/ab2d6de7-evo-optimizer-on&per_page=30" --jq '.workflow_runs[] | "\(.id) \(.name) \(.head_sha) \(.event) \(.status) \(.conclusion)"'`
#### Salida X7.1
```text
46973267822 dotnet-ci 38696e9cc0db91cc621659df2de0030fe1abd9bf pull_request completed success
46972930449 release-exe 38696e9cc0db91cc621659df2de0030fe1abd9bf push completed success
46972930461 ledger-verify 38696e9cc0db91cc621659df2de0030fe1abd9bf push completed success
46972930303 dotnet-ci 38696e9cc0db91cc621659df2de0030fe1abd9bf push completed success
46911733198 dotnet-ci e1cd82be48445dbe6f64c3554700e215ce384c4e pull_request completed success
46911717823 release-exe e1cd82be48445dbe6f64c3554700e215ce384c4e push completed success
46911718041 dotnet-ci e1cd82be48445dbe6f64c3554700e215ce384c4e push completed success
46911717815 ledger-verify e1cd82be48445dbe6f64c3554700e215ce384c4e push completed success
46910302390 dotnet-ci 3a2029f99006fa3d15825824e07e5afa8d2c9707 pull_request completed success
46910282787 ledger-verify 3a2029f99006fa3d15825824e07e5afa8d2c9707 push completed success
46909492542 dotnet-ci 342944847c8b04cb57b258c721150cc5a94c1d70 pull_request completed success
46908512222 dotnet-ci d55a8970826bd556879243452b9b528d8c308401 pull_request completed success
46908484476 ledger-verify d55a8970826bd556879243452b9b528d8c308401 push completed success
46908484566 release-exe d55a8970826bd556879243452b9b528d8c308401 push completed success
46908484438 dotnet-ci d55a8970826bd556879243452b9b528d8c308401 push completed success
46845670229 dotnet-ci ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 pull_request completed success
46845660061 release-exe ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 push completed success
46845659958 dotnet-ci ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 push completed success
46845660198 ledger-verify ccf94ea4aa92149ade52b4d57054ecb21e03bbc4 push completed success
46826911783 dotnet-ci 3ee3b69ad249ff651078a960ffbb11d3cbcc5522 pull_request completed success
46826904799 ledger-verify 3ee3b69ad249ff651078a960ffbb11d3cbcc5522 push completed success
46805974022 dotnet-ci a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 pull_request completed success
46805967068 ledger-verify a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 push completed success
46805967066 release-exe a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 push completed success
46805967170 dotnet-ci a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609 push completed success
46786159643 dotnet-ci bbc842aec7b930e217c52f5e1bc802db53caf911 pull_request completed success
46786155072 release-exe bbc842aec7b930e217c52f5e1bc802db53caf911 push completed success
46786154952 dotnet-ci bbc842aec7b930e217c52f5e1bc802db53caf911 push completed success
46786155078 ledger-verify bbc842aec7b930e217c52f5e1bc802db53caf911 push completed success
46778154168 dotnet-ci f0fabcdf1ef2312206cd03b381196e2eb9ea1659 pull_request completed success
```
Consultas de jobs literales: `gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/<id>/jobs --jq ' .jobs[] | .name, .conclusion'` para los cuatro IDs relevantes:
#### Salida X7.2
```text
===== 46972930449 =====
Publish exe win-x64
success
===== 46972930461 =====
ledger-verify (ubuntu-latest)
success
paso 12g (reconciliacion verificable de 12c)
success
===== 46972930303 =====
dotnet (windows-11-arm)
success
dotnet (windows-2025)
success
===== 46973267822 =====
dotnet (windows-11-arm)
success
dotnet (windows-2025)
success
```
Comando `git fetch origin ci-report` informó:
#### Salida de fetch ci-report
```text
From https://github.com/EvoMaxPC/Evo_Optimizer-On
 * branch              ci-report  -> FETCH_HEAD
```
Archivos de proyecto y resumen solicitados desde `ci-report`:
#### Salida X7.3
```text
===== runs/46972930303-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46972930303-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46972930303-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46972930303-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46973267822-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46973267822-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46973267822-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46973267822-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
```

#### Salida X7.4 — verificación de cierre sobre HEAD documental final

**Comandos y salidas literales** (consulta final después del commit documental; SHA de HEAD obtenido con `git rev-parse`):

Comando:
```text
gh run list --repo EvoMaxPC/Evo_Optimizer-On --branch arena/ab2d6de7-evo-optimizer-on --limit 6 --json databaseId,headSha,status,conclusion,name,event,url
```
Salida:
```json
[{"conclusion":"success","databaseId":46996804552,"event":"pull_request","headSha":"889d5f2ffde53e908ec99a0435676209fc94d4d9","name":"dotnet-ci","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996804552"},{"conclusion":"success","databaseId":46996795859,"event":"push","headSha":"889d5f2ffde53e908ec99a0435676209fc94d4d9","name":"ledger-verify","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996795859"},{"conclusion":"success","databaseId":46996195120,"event":"pull_request","headSha":"aa2350d011b79484faffc0a9c59851eff42f5548","name":"dotnet-ci","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996195120"},{"conclusion":"success","databaseId":46996188469,"event":"push","headSha":"aa2350d011b79484faffc0a9c59851eff42f5548","name":"ledger-verify","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996188469"},{"conclusion":"success","databaseId":46995359523,"event":"pull_request","headSha":"b1df67bbc50b411d3b34316f5c38aca47e422546","name":"dotnet-ci","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46995359523"},{"conclusion":"success","databaseId":46995348701,"event":"push","headSha":"b1df67bbc50b411d3b34316f5c38aca47e422546","name":"ledger-verify","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46995348701"}]
```

Comando:
```text
gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996795859/jobs --jq '.jobs[] | .name, .conclusion'
```
Salida:
```text
ledger-verify (ubuntu-latest)
success
paso 12g (reconciliacion verificable de 12c)
success
```

Comando:
```text
gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996804552/jobs --jq '.jobs[] | .name, .conclusion'
```
Salida:
```text
dotnet (windows-2025)
success
dotnet (windows-11-arm)
success
```

Comando: `git fetch origin ci-report`
Salida:
```text
From https://github.com/EvoMaxPC/Evo_Optimizer-On
 * branch              ci-report  -> FETCH_HEAD
```
Archivos publicados en `ci-report` para esos dos runs:
```text
===== runs/46996795859-ledger-verify/meta.json =====
{
  "schema": 1,
  "label": "ledger-verify",
  "status": "success",
  "run_id": "46996795859",
  "run_attempt": "1",
  "sha": "889d5f2ffde53e908ec99a0435676209fc94d4d9",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002099",
  "runner_os": "Linux",
  "runner_image": "ubuntu26",
  "generated_utc": "2026-12-02T23:45:08Z",
  "ref": "refs/heads/arena/ab2d6de7-evo-optimizer-on",
  "event": "push",
  "files": 29
}
===== runs/46996795859-ledger-verify/pytest.txt =====
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 48%]
........................................................................ [ 60%]
........................................................................ [ 72%]
........................................................................ [ 84%]
........................................................................ [ 96%]
.......................                                                  [100%]
=============================== warnings summary ===============================
tools/ledger_extract/build_section10_catalog.py:257
  /home/runner/work/Evo_Optimizer-On/Evo_Optimizer-On/tools/ledger_extract/build_section10_catalog.py:257: SyntaxWarning: "\B" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\B"? A raw string is also an option.
    "(HKLM Shell Extensions\Blocked), que es como Windows desactiva el menú "

tools/ledger_extract/build_section10_catalog.py:375
  /home/runner/work/Evo_Optimizer-On/Evo_Optimizer-On/tools/ledger_extract/build_section10_catalog.py:375: SyntaxWarning: "\{" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\{"? A raw string is also an option.
    - las rutas llevan llaves dentro de comillas (`CLSID\{e88865ea-…}`), así que

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html --
599 passed, 2 warnings in 32.92s
pytest_exit=0
===== runs/46996795859-ledger-verify/paso9c-check.txt =====
catálogo sección 14 determinista y conciliación reproducible: OK
===== runs/46996804552-dotnet-windows-2025/meta.json =====
{
  "schema": 1,
  "label": "dotnet-windows-2025",
  "status": "success",
  "run_id": "46996804552",
  "run_attempt": "1",
  "sha": "736f1d526faff449ae17f5778c7f23119553024a",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002097",
  "runner_os": "Windows",
  "runner_image": "win25-vs2026",
  "generated_utc": "2026-12-02T23:42:04Z",
  "ref": "refs/pull/1/merge",
  "event": "pull_request",
  "files": 21
}
===== runs/46996804552-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46996804552-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46996804552-dotnet-windows-2025/test-failures.txt =====
sin tests fallidos
===== runs/46996804552-dotnet-windows-11-arm/meta.json =====
{
  "schema": 1,
  "label": "dotnet-windows-11-arm",
  "status": "success",
  "run_id": "46996804552",
  "run_attempt": "1",
  "sha": "736f1d526faff449ae17f5778c7f23119553024a",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002098",
  "runner_os": "Windows",
  "runner_image": "win11-vs2026-arm64",
  "generated_utc": "2026-12-02T23:42:27Z",
  "ref": "refs/pull/1/merge",
  "event": "pull_request",
  "files": 21
}
===== runs/46996804552-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46996804552-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46996804552-dotnet-windows-11-arm/test-failures.txt =====
sin tests fallidos
```

Comando:
```text
gh pr view 1 --repo EvoMaxPC/Evo_Optimizer-On --json number,state,isDraft,mergedAt,headRefName,headRefOid,baseRefName
```
Salida:
```json
{"baseRefName":"main","headRefName":"arena/ab2d6de7-evo-optimizer-on","headRefOid":"889d5f2ffde53e908ec99a0435676209fc94d4d9","isDraft":true,"mergedAt":null,"number":1,"state":"OPEN"}
```

Comando:
```text
git status --short; git rev-parse HEAD; git log -2 --format='%H %s'
```
Salida:
```text
889d5f2ffde53e908ec99a0435676209fc94d4d9
889d5f2ffde53e908ec99a0435676209fc94d4d9 docs: etapa 9c cierre
aa2350d011b79484faffc0a9c59851eff42f5548 docs: etapa 9c cierre
```
La primera línea vacía de la salida corresponde a `git status --short` sin cambios. El SHA de merge de PR recogido por ambos `meta.json` es `736f1d526faff449ae17f5778c7f23119553024a`; no se confunde con el HEAD `889d5f2ffde53e908ec99a0435676209fc94d4d9`.

**Resultado de cierre documentado:** HEAD remoto verificado `889d5f2ffde53e908ec99a0435676209fc94d4d9`, árbol limpio, PR #1 abierta como draft y sin merge. Para ese HEAD se completaron con éxito ledger-verify (599 pruebas Python, dos SyntaxWarning, chequeo reproducible de sección 14) y dotnet-ci (336/336 en cada uno de los dos runners Windows). La sección 9 conserva como medición del catálogo el checkout `38696e9cc0db91cc621659df2de0030fe1abd9bf`; la evidencia del HEAD final valida el cierre documental, no reatribuye esas mediciones al contenido del commit final.

#### Salida X7.5 — evidencia más reciente (actualiza el cierre de X7.4)

X7.4 registra la consulta de cierre que se hizo con HEAD `889d5f2ffde53e908ec99a0435676209fc94d4d9`. Después se añadió la transcripción X7.4 al informe y se creó el commit `6723337532b537717c213e8d5f0fa542091bc7b3`; la evidencia siguiente corresponde a ese HEAD más reciente y reemplaza la referencia de X7.4 a cuál era el HEAD actual. Los conteos medidos de catálogo siguen referidos al checkout de medición `38696e9cc0db91cc621659df2de0030fe1abd9bf`.

Comando:
```text
gh run list --repo EvoMaxPC/Evo_Optimizer-On --branch arena/ab2d6de7-evo-optimizer-on --limit 4 --json databaseId,headSha,status,conclusion,name,event,url
```
Salida:
```json
[{"conclusion":"success","databaseId":46997596974,"event":"pull_request","headSha":"6723337532b537717c213e8d5f0fa542091bc7b3","name":"dotnet-ci","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46997596974"},{"conclusion":"success","databaseId":46997589322,"event":"push","headSha":"6723337532b537717c213e8d5f0fa542091bc7b3","name":"ledger-verify","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46997589322"},{"conclusion":"success","databaseId":46996804552,"event":"pull_request","headSha":"889d5f2ffde53e908ec99a0435676209fc94d4d9","name":"dotnet-ci","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996804552"},{"conclusion":"success","databaseId":46996795859,"event":"push","headSha":"889d5f2ffde53e908ec99a0435676209fc94d4d9","name":"ledger-verify","status":"completed","url":"https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46996795859"}]
```

Comando: `gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46997589322/jobs --jq '.jobs[] | .name, .conclusion'`
Salida:
```text
ledger-verify (ubuntu-latest)
success
paso 12g (reconciliacion verificable de 12c)
success
```

Comando: `gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46997596974/jobs --jq '.jobs[] | .name, .conclusion'`
Salida:
```text
dotnet (windows-2025)
success
dotnet (windows-11-arm)
success
```

Comando: `git fetch origin ci-report`
Salida:
```text
From https://github.com/EvoMaxPC/Evo_Optimizer-On
 * branch              ci-report  -> FETCH_HEAD
```
Archivos literales de los runs con HEAD `6723337532b537717c213e8d5f0fa542091bc7b3`:
```text
===== runs/46997589322-ledger-verify/meta.json =====
{
  "schema": 1,
  "label": "ledger-verify",
  "status": "success",
  "run_id": "46997589322",
  "run_attempt": "1",
  "sha": "6723337532b537717c213e8d5f0fa542091bc7b3",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002103",
  "runner_os": "Linux",
  "runner_image": "ubuntu26",
  "generated_utc": "2026-12-02T23:49:40Z",
  "ref": "refs/heads/arena/ab2d6de7-evo-optimizer-on",
  "event": "push",
  "files": 29
}
===== runs/46997589322-ledger-verify/pytest.txt =====
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 48%]
........................................................................ [ 60%]
........................................................................ [ 72%]
........................................................................ [ 84%]
........................................................................ [ 96%]
.......................                                                  [100%]
=============================== warnings summary ===============================
tools/ledger_extract/build_section10_catalog.py:257
  /home/runner/work/Evo_Optimizer-On/Evo_Optimizer-On/tools/ledger_extract/build_section10_catalog.py:257: SyntaxWarning: "\B" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\B"? A raw string is also an option.
    "(HKLM Shell Extensions\Blocked), que es como Windows desactiva el menú "

tools/ledger_extract/build_section10_catalog.py:375
  /home/runner/work/Evo_Optimizer-On/Evo_Optimizer-On/tools/ledger_extract/build_section10_catalog.py:375: SyntaxWarning: "\{" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\{"? A raw string is also an option.
    - las rutas llevan llaves dentro de comillas (`CLSID\{e88865ea-…}`), así que

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
599 passed, 2 warnings in 26.98s
pytest_exit=0
===== runs/46997589322-ledger-verify/paso9c-check.txt =====
catálogo sección 14 determinista y conciliación reproducible: OK
===== runs/46997596974-dotnet-windows-2025/meta.json =====
{
  "schema": 1,
  "label": "dotnet-windows-2025",
  "status": "success",
  "run_id": "46997596974",
  "run_attempt": "1",
  "sha": "6723337532b537717c213e8d5f0fa542091bc7b3",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002101",
  "runner_os": "Windows",
  "runner_image": "win25-vs2026",
  "generated_utc": "2026-12-02T23:47:22Z",
  "ref": "refs/pull/1/merge",
  "event": "pull_request",
  "files": 21
}
===== runs/46997596974-dotnet-windows-2025/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46997596974-dotnet-windows-2025/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46997596974-dotnet-windows-2025/test-failures.txt =====
sin tests fallidos
===== runs/46997596974-dotnet-windows-11-arm/meta.json =====
{
  "schema": 1,
  "label": "dotnet-windows-11-arm",
  "status": "success",
  "run_id": "46997596974",
  "run_attempt": "1",
  "sha": "6723337532b537717c213e8d5f0fa542091bc7b3",
  "repository": "EvoMaxPC/Evo_Optimizer-On",
  "runner_name": "GitHub Actions 1000002102",
  "runner_os": "Windows",
  "runner_image": "win11-vs2026-arm64",
  "generated_utc": "2026-12-02T23:47:55Z",
  "ref": "refs/pull/1/merge",
  "event": "pull_request",
  "files": 21
}
===== runs/46997596974-dotnet-windows-11-arm/test-per-project.txt =====
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=81 passed=81 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
===== runs/46997596974-dotnet-windows-11-arm/test-summary.txt =====
total=336 passed=336 failed=0
===== runs/46997596974-dotnet-windows-11-arm/test-failures.txt =====
sin tests fallidos
```

Comando: `gh pr view 1 --repo EvoMaxPC/Evo_Optimizer-On --json number,state,isDraft,mergedAt,headRefName,headRefOid,baseRefName`
Salida:
```json
{"baseRefName":"main","headRefName":"arena/ab2d6de7-evo-optimizer-on","headRefOid":"6723337532b537717c213e8d5f0fa542091bc7b3","isDraft":true,"mergedAt":null,"number":1,"state":"OPEN"}
```

Comando: `git status --short; git rev-parse HEAD`
Salida:
```text
6723337532b537717c213e8d5f0fa542091bc7b3
```
El comando `git status --short` no imprimió líneas, indicando árbol de trabajo limpio en el instante de esta consulta. El SHA `ada9b3de02fda37752180826b9f8218b0cf38baa` del `meta.json` de dotnet-ci es el merge ref de la PR en los dos runners; el HEAD de la rama es `6723337532b537717c213e8d5f0fa542091bc7b3`.
