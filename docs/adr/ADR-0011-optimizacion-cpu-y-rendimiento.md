# ADR-0011 — Sección 5: optimización de CPU y rendimiento

- **Estado**: Aceptado
- **Decide**: incorporar 34 capacidades con sectionId 5 (14 Implemented y 20 Specified), ledger corregido para líneas 147–174, MPO con conflicto simétrico, reutilización de 6 líneas, y dejar Specified por hardware no detectable, comandos no reversibles y herramientas del origen ausentes
- **Contexto de código**: `src/Evo.Core/Models/CapabilityRules.cs` (reglas R1-R3, riesgo), `src/Evo.Core/Actions/CommandAllowlist.cs` (sin cambios en esta etapa), `src/Evo.Core/Models/ISystemEnvironment.cs` (solo CurrentBuild, UBR, EditionID, InstallationType, Architecture, IsAdmin, IsElevated), `catalog/capabilities/section5_cpu_performance.json` (sección 5, 34 capacidades), `catalog/capabilities/section4_services.json` (services.winutil.svchostsplit), `catalog/capabilities/section8_startup_shutdown.json` (power.ultimate-performance), `catalog/capabilities/section9_system_registry.json` (system.game-mode.enable), `catalog/capabilities/section10_explorer_ui.json` (ui.taskbar.end-task), `catalog/capabilities/section13_security.json` (security.fth), `tools/ledger_extract/verify_catalog_coverage.py` (DECLARED_SOURCES, COMPLETED_SECTIONS +5), `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES 25 líneas), `tools/ledger_extract/build_section5_catalog.py`, `tools/ledger_extract/build_section13_catalog.py`, `inventory/ledger/inventory-reconciliation.tsv` (líneas 147–174), `inventory/ledger/upstream-capability-map.tsv`
- **Relacionado**: ADR-0003 (reversibilidad y restauración), ADR-0005 (expresividad del motor), ADR-0008 (acción shell) y ADR-0010 (sección 11, R1 por descubrimiento). La línea 174 es nota metodológica general y ninguna capacidad de la sección 5 se presenta como recomendada por defecto.

## Contexto

La sección 5 del inventario (optimización de CPU y rendimiento) tiene 28 líneas (147–174) con encabezados WinUtil y AtlasOS. El motor solo expresa registro y comandos de una lista cerrada; muchos ítems requieren detectar hardware, ejecutar powercfg/fsutil/wevtutil/rundll32, replicar planes de energía, crear tareas programadas, copiar herramientas del origen o descubrir servicios con svchost en ejecución, por lo que no se pueden expresar con valores fijos. La línea 174 ("Importante: algunas de estas modificaciones son dependientes del hardware y de la versión de Windows. No se deben aplicar indiscriminadamente.") impone que ninguna capacidad se presente como recomendada por defecto y que cada una declare su condición de hardware/versión. Varias capacidades comparten claves (MPO, efectos visuales) y deben declararse en conflicto. Seis líneas se asignan a capacidades ya existentes en otras secciones y no se duplican.

## Decisión

### 1. Regla del inventario (línea 174): ninguna recomendada por defecto, condición de hardware/versión y riesgo Medium para dependientes de hardware

Ninguna capacidad de la sección 5 se presenta como recomendada por defecto. Cada una declara en su nota técnica una línea "Condición de hardware/versión" que cita la limitación del pin (depende de GPU/driver, SMT/Hyper-Threading, batería, firmware). Las que dependen del hardware (MPO, estados de reposo del procesador, plan de energía en corriente alterna, resolución de temporizador, agrupación de servicios) se clasifican riesgo Medium, con confirmación Summary y restauración RestorePoint, siguiendo la regla de riesgo de ADR-0003/ADR-0005.

### 2. Motor sin datos de hardware: toda condición que exija detectar hardware deja Specified (R1)

El motor no expone datos de hardware. `ISystemEnvironment` solo expone `CurrentBuild`, `UBR`, `EditionID`, `InstallationType`, `Architecture`, `IsAdmin` e `IsElevated`. Por eso toda condición que exija detectar hardware (por ejemplo "Hyper-Threading/SMT activo" para los estados de reposo del procesador, o GPU específica para MPO) deja la capacidad en Specified por R1 estricta. Afecta a `performance.cpu-idle.disable` (Test-AtlasCpuIdleDisableSupported), `power.saving.disable`/`power.saving.enable` (plan AC con GUID fijo, verifica hardware), y `performance.timer-resolution.enable` (beneficio dependiente de carga).

### 3. Allowlist de comandos no se amplía: powercfg, fsutil, wevtutil y rundll32 no son reversibles y no coinciden con allowlist

La allowlist de comandos no se amplía. `powercfg` (power plan, CPU Idle), `fsutil` (NTFS lastaccess/8dot3) y `wevtutil` (SleepStudy) no son reversibles por el motor con deshacer exacto, y el test `DefaultAllowlistEqualsImplementedCatalogCommands` obliga a que la allowlist coincida con las capacidades Implemented. Esas capacidades quedan Specified: `performance.cpu-idle.*`, `power.saving.*`, `performance.ntfs.optimize` y `power.sleep-study.*`. `security.fth.disable` permanece Implemented y solo expresa el valor de registro según la decisión 9, con deuda documentada por el comando `rundll32 fthsvc.dll,FthSysprepSpecialize` no reversible.

### 4. Herramientas o scripts del origen que EVO no trae no se copian: dependen de pieza propia

Herramientas o scripts del origen que EVO no trae no se copian. Afecta a `SetTimerResolution.exe` (0,506 ms, `performance.timer-resolution.enable`), `Invoke-AtlasPriorityLaunch.ps1` (6 prioridades con UAC, `performance.run-with-priority.*`), `Import-PowerPlanFile.ps1` (handler .pow con elevación, `power.plan-file-association.add`) y lanzadores `.cmd` de CPU Idle (`performance.cpu-idle.context-menu-*`). Las capacidades que dependen de ellos quedan Specified hasta que EVO tenga una pieza propia con licencia verificada.

### 5. Agrupación de servicios: dos mecanismos distintos que no se unen ni entran en conflicto

Hay dos mecanismos distintos de agrupación de servicios. WinUtil usa umbral en KB (`SvcHostSplitThresholdInKB` en `HKLM\SYSTEM\CurrentControlSet\Control`, ya en `services.winutil.svchostsplit`, Specified por valor dependiente de RAM). Atlas usa marca por servicio (`SvcHostSplitDisable=1` por servicio con `svchost.exe`, excepto Xbox, en `performance.svchost-split.disable`, Specified por recorrido dinámico). No se unen, no entran en conflicto, y los dos orígenes se contradicen sobre qué equipos lo necesitan (WinUtil: ≤12 GB RAM; Atlas: memoria rica). Ambos quedan documentados con la contradicción.

### 6. MPO: tres capacidades opuestas con conflicto simétrico

MPO se modela con tres capacidades opuestas con conflicto simétrico: `graphics.mpo.enable` (Low, borrar OverlayTestMode y DisableOverlays), `graphics.mpo.disable-compat` (Medium, OverlayTestMode=5) y `graphics.mpo.disable-full` (Medium, ambos valores). Las tres escriben las mismas dos claves y se declaran `conflictsWith` simétrico entre sí. Valores del pin `WPFMultiplaneOverlay` (config/tweaks.json:1589, Combobox con Values por estado).

### 7. Efectos visuales: conflicto simétrico con ui.visual-effects.minimal

Efectos visuales de WinUtil (`performance.visual-effects.best-performance`, 10 valores + UserPreferencesMask binario `kBIDgBAAAAA=`) y los de la capacidad `ui.visual-effects.minimal` (sección 10, Atlas Animation.psd1) escriben las mismas claves (`HKCU\Control Panel\Desktop`, `WindowMetrics`, `Explorer\Advanced`, `DWM`) con valores distintos. Se declaran `conflictsWith` simétrico entre ambas.

### 8. Reutilización: líneas 148, 149, 150, 151, 155 y 164 se asignan a capacidades existentes

Las líneas 148, 149, 150, 151, 155 y 164 se asignan a capacidades existentes y no se duplican en la sección 5: 148 → `services.winutil.svchostsplit` (sección 4), 149 → `power.ultimate-performance.enable` (sección 8), 150 → `power.ultimate-performance.disable` (sección 8), 151 → `system.game-mode.enable` (sección 9), 155 → `ui.taskbar.end-task` (sección 10), 164 → `security.fth.disable`/`security.fth.enable` (sección 13). Se declaran en `DECLARED_SOURCES` de `verify_catalog_coverage.py`.

### 9. Reserva declarada: security.fth.disable solo expresa valor de registro

`security.fth.disable` es Implemented pero solo expresa el valor de registro `HKLM\SOFTWARE\Microsoft\FTH Enabled=0`. El origen además ejecuta `rundll32 fthsvc.dll,FthSysprepSpecialize` en x64 (restablecer FTH) y quita una carpeta en ARM64 (RemovePaths). Por R1 estricta sería Specified (comando no reversible, arquitectura). No se cambia en esta etapa y queda para revisión como deuda documentada.

### 10. Reglas de riesgo aplicadas: TrustedInstaller y tarea programada

TrustedInstaller exige Risk ≥ High (`CapabilityRules.cs:189`): `performance.fso-game-bar.disable` (High, TrustedInstaller, quita AppxOverlay) cumple. R3 aplica a tarea programada persistente de temporizador: `performance.timer-resolution.enable` instala tarea `\Force Timer Resolution` (LogonTrigger, S-1-5-18, HighestAvailable) y requiere Risk Medium con punto de restauración.

## Consecuencias

- Las capacidades Specified de la sección 5 quedan pendientes de detección de hardware, comando reversible o herramienta propia; el ledger queda Mapped sin huecos.
- MPO y efectos visuales quedan con conflictos simétricos verificables en validador.
- La allowlist no cambia; `DefaultAllowlistEqualsImplementedCatalogCommands` sigue pasando.
- Dos mecanismos de SvcHostSplit coexisten sin conflicto ni unión, con contradicción documentada.
- FTH queda con deuda explícita para revisión futura.

## Alternativas descartadas

- Presentar capacidades de la sección 5 como recomendadas por defecto: la línea 174 lo impide.
- Ampliar allowlist con powercfg/fsutil/wevtutil/rundll32: no son reversibles por motor y romperían invariante de allowlist.
- Copiar SetTimerResolution.exe o lanzadores .cmd del origen: licencia no verificada y herramienta externa.
- Unir los dos SvcHostSplit en una sola capacidad: mecanismos y claves distintas (KB vs marca por servicio).
- Modelar MPO con una sola capacidad: pin tiene 3 estados con valores distintos en Combobox.
