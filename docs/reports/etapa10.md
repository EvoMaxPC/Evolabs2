# ETAPA 10 — ejecución restringida de `CommandAction`

## 1. Resultado

Estado técnico: completado. Se ejecutan comandos Windows solo cuando ejecutable y lista ordenada de argumentos coinciden con un par exacto de `CommandAllowlist`. El runner usa `ProcessStartInfo.ArgumentList` y no invoca shell. Un comando no se clasifica como reversible; los fallos del flujo se someten a las políticas del coordinador.

El catálogo de sección 14 conserva 144 capacidades: 91 `Implemented`, 53 `Specified`, 0 `Stub`. Se implementan exactamente `repair.sfc-scan`, `repair.dism-restore-health` y `repair.disk-check`. No se modifican los campos protegidos de esas capacidades. ADR-0003 registra 16 capacidades irreversibles; su anexo enumera las 16 de forma coherente.

Rama: `arena/5e6b0783-evo-optimizer-on`. El PR #2 queda borrador y abierto. Código verificado: `90eca21dd4aa1a8df4f32f31e2f18c238f17c5a6`. Informe: este archivo. El SHA de HEAD que contiene este informe se registra en la corrida de verificación final.

## 2. Números antes/después

| Medida | Base `f650b42997ffb7d9978fc2f6dbd1314bcf4ddf3f` | Resultado de la etapa |
| --- | ---: | ---: |
| Capacidades | 144 | 144 |
| Implemented | 88 | 91 |
| Specified | 56 | 53 |
| Stub | 0 | 0 |
| Acciones de catálogo | 355 | 358 |
| Acciones `Command` | 23 | 26 |

Las tres transiciones de estado corresponden solo a `repair.sfc-scan`, `repair.dism-restore-health` y `repair.disk-check`. Risk, Confirmation, reversibility, restore, privilege, securityImpact, sectionId, name y description mantienen sus valores de la base para esas tres entradas.

## 3. Comando, códigos y timeout por capacidad

| Capacidad | Ejecutable y argumentos exactos | Códigos aceptados | Timeout |
| --- | --- | --- | ---: |
| `repair.sfc-scan` | `sfc.exe` `[/scannow]` | `[0]` | 3600 s |
| `repair.dism-restore-health` | `dism.exe` `[/online, /cleanup-image, /restorehealth]` | `[0, 3010]` | 3600 s |
| `repair.disk-check` | `chkdsk.exe` `[/scan, /perf]` | `[0, 1, 2]` | 3600 s |

Evidencia en los pins: WinUtil `70c23c80641d7370532af2f619b2842658600842`, `functions/public/Invoke-WPFSystemRepair.ps1:19-58` (CHKDSK 1/2, DISM 3010; los códigos distintos de cero no listados fallan; SFC no declara éxito no-cero). Atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`, `package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:20-22` declara `[0]` para SFC; `package/Executables/AtlasModules/Scripts/Tweaks/README.md:219-221` documenta 3010 como código DISM aceptable en entradas `Run`.

Atlas agrega `/NoRestart` a su invocación DISM en `package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:13-15`. Ese vector alternativo no se expresa en la acción canónica y no se incluye en la allowlist.

## 4. Causa 2a y resultado 2b

### Causa 2a

El pin de Atlas contiene un vector DISM distinto del que expresa el catálogo de sección 14: Atlas agrega `/NoRestart`; WinUtil ejecuta `/online /cleanup-image /restorehealth`. La allowlist anterior tenía el par Atlas aunque ninguna capacidad `Implemented` lo expresaba. Así, el catálogo y la política ejecutable no coincidían exactamente. La verificación inicial señaló también ausencia del commit documental único, falta de una corrida de publicación identificable como `publish` para `ca39d84a2c0d97d1dd15232ad0c2c38d70d6133b` y encabezados de informe incompatibles con el validador.

### Resultado 2b

Se quitó el par con `/NoRestart`; generador, catálogo y ADR-0005 describen la diferencia de los pins. Se añadieron `DefaultAllowlistEqualsImplementedCatalogCommands` y una prueba DryRun que rechaza un vector no permitido antes de invocar al runner. Se nombró el workflow `release-exe publish`. En el commit de código `90eca21dd4aa1a8df4f32f31e2f18c238f17c5a6`, `dotnet-ci`, `ledger-verify` y publicación terminaron con éxito: runs 47110793063, 47110783497 y 47110783461, respectivamente. Cada runner Windows informó 388/388 tests aprobados; la suite Python informó 599 aprobados.

## 5. Hechos de la app

- `src/Evo.App/MainWindow.xaml.cs` registra `ProcessCommandRunner(CommandAllowlist.Default)`.
- El runner usa `UseShellExecute = false`, `ArgumentList`, redirección de stdout/stderr, decodificación de salida y terminación del árbol de procesos al cancelar o exceder timeout.
- `MainWindow` configura `FakeRestorePointService { Available = false }`. La app cierra la ejecución cuando una capacidad requiere punto de restauración; esto no acredita la implementación de un proveedor nativo de puntos de restauración.
- `MainViewModel.Apply` comprueba disponibilidad antes de ejecutar las capacidades que exigen punto de restauración; `EngineCoordinator` vuelve a aplicar la política durante `Execute`.
- No hay SDK .NET local en el entorno. `dotnet restore`, `build` y `test` se verificaron en CI para `windows-2025` y `windows-11-arm`.

## 6. DESVIACIONES

(a) **Vector DISM Atlas.** Antes: la allowlist incluía `/NoRestart`. Después: solo queda el vector canónico expresado por el catálogo. Evidencia: `CommandAllowlist.cs`, ADR-0005 y `CommandActionPolicyTests.cs`.

(b) **Descripción de procedencia.** Antes: el texto generado atribuyó a WinUtil y Atlas el mismo vector. Después: `build_section14_catalog.py` y el JSON distinguen la variante Atlas. Evidencia: `build_section14_catalog.py --check` y `ledger-verify` exitosos.

(c) **Correspondencia catálogo/política.** Antes: no había igualdad exacta comprobada en test. Después: el test compara todos los pares Command `Implemented` con `CommandAllowlist.Default`. Evidencia: `StageTenCommandCatalogTests.DefaultAllowlistEqualsImplementedCatalogCommands`.

(d) **Rechazo en simulación.** Antes: faltaba el caso de comando ajeno a allowlist en DryRun. Después: se verifica rechazo antes de llamar al runner. Evidencia: `CommandActionPolicyTests.cs`.

(e) **Cancelación del proceso.** Antes: el test dependía de PowerShell. Después: usa `cmd.exe` y `ping` en Windows y verifica propagación de cancelación. Evidencia: `CommandRunnerTests.cs` y los dos jobs Windows exitosos.

(f) **Salida del proceso.** La política de ejecución ahora configura redirección de ambas salidas y decodificación con límites. Evidencia: `ProcessCommandRunner.cs`, `CommandOutputDecoder.cs` y `CommandAllowlistAndDecoderTests.cs`.

(g) **Publicación identificable.** Antes: el nombre del workflow no coincidía con el filtro `Publish exe`. Después: el workflow se llama `Publish exe`. Evidencia: `.github/workflows/release-exe.yml` y run 47110783461.

(h) **Punto de restauración en la app.** La composición actual usa un fake no disponible y se cierra ante requisitos de restauración; no se presenta como proveedor nativo implementado. Evidencia: `MainWindow.xaml.cs`, `MainViewModel.cs` y tests del coordinador.

(i) **Compilación .NET local.** No hay SDK local; la comprobación se hizo en CI, no se afirma compilación local. Evidencia: `dotnet-ci` run 47110793063, ambos runners en éxito y 388/388 por runner.

## 7. Capacidades Specified con ADR-0005 pendiente

Estas 21 capacidades permanecen `Specified`; la nota técnica mantiene la referencia indicada. No avanzan a `Implemented` en ETAPA 10:

`privacy.telemetry.no-telemetry-package`, `repair.dns-benchmark`, `repair.edge-state-detection`, `repair.environment-report`, `repair.explorer-restart`, `repair.installed-appx-detection`, `repair.microsoft-store-reset`, `repair.network-adapter-defaults`, `repair.network-configuration-reset`, `repair.ntp-fix`, `repair.package-log-summary`, `repair.process-explorer-install-removal`, `repair.recent-logs`, `repair.safe-mode`, `repair.service-state-backup`, `repair.service-state-restoration`, `repair.system-health-check`, `repair.tweak-state-detection`, `repair.windows-installer-errors`, `repair.winget-reinstall`, `repair.winget-trust-verification`.
