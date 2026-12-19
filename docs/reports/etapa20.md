# Etapa 20 — Sección 5 (Optimización de CPU y Rendimiento)

Generado: 2026-12-14 · Rama: `arena/5e6b0783-evo-optimizer-on` · Pins fijados en `inventory/upstream.lock.json`

## 1. Resumen

La etapa 20 incorpora la sección 5 del inventario (optimización de CPU y rendimiento) con 34 capacidades en `catalog/capabilities/section5_cpu_performance.json` (14 Implemented y 20 Specified), corrige el ledger para líneas 147–174 (25 Mapped nuevas, 3 Informative-Header), y documenta decisiones en ADR-0011. No hay cambios en `src/` ni en `CommandAllowlist`.

## 2. Alcance y fuentes

**Alcance:** catálogo, ledger y documentación de la sección 5 (OPTIMIZACIÓN DE CPU Y RENDIMIENTO) del inventario aplanado (28 líneas, 147 a 174: 3 encabezados informativos, 25 Mapped, 0 Absent-At-Pin tras corrección).

**Fuentes fijadas (no se copia código, solo literales):**
- **WinUtil** `70c23c80641d7370532af2f619b2842658600842` (ChrisTitusTech/winutil, commit 2026-11-18) — `config/tweaks.json` (WPFMultiplaneOverlay, WPFTweaksDisplay, WPFTweaksDisableBGapps, WPFTweaksHiber, WPFTweaksServices, WPFAddUltPerf, WPFRemoveUltPerf, WPFToggleGameMode), `config/feature.json` (WPFPanelPower)
- **Atlas** `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f` (Atlas-OS/Atlas, commit 2026-11-23) — `package/Executables/AtlasModules/Scripts/Tweaks/performance/*.psd1` (config-mmcss, win32-priority-separation, config-automatic-maintenance, disable-background-apps, disable-game-bar, respect-power-modes-search, disable-auto-folder-discovery, disable-service-host-split, optimize-ntfs, disable-sleep-study), `Scripts/Tweaks/scripts/set-power-settings.psd1` (HiberbootEnabled), `Scripts/Tweaks/qol/explorer/import-power-plan.psd1`, `Toggles/General/{CpuIdle,CpuIdleContextMenu,PowerSaving,Hibernation,BackgroundApps,SleepStudy,TimerResolution,FSOGameBar}.psd1`, `Toggles/Interface/RunWithPriority.psd1`, `Toggles/Security/FaultTolerantHeap.psd1`, `Scripts/Modules/Atlas.Hardware/Domain/Power.ps1`, `docs/power-saving-policy.md`, `Other/Force Timer Resolution.xml`

**Generadores:** `tools/ledger_extract/build_section5_catalog.py` (determinista, orden por id, LF, UTF-8 sin BOM, 3 espacios) → `catalog/capabilities/section5_cpu_performance.json` (34 capacidades). `tools/ledger_extract/build_section13_catalog.py` corrige `security.fth` ledger_ref para cubrir `performance/disable-fth`. `tools/ledger_extract/build_section9_catalog.py` añade conflicto `system.hibernation.hide`↔`power.hibernation.enable`. `build_final_reconciliation.py` corrige ledger vía `MAPPED_OVERRIDES` (25 entradas §5). `build_upstream_capability_map.py` verifica cobertura.

**ADR:** `docs/adr/ADR-0011-optimizacion-cpu-y-rendimiento.md` (Aceptado) — 10 decisiones: línea 174 sin recomendados, hardware no detectable→Specified, allowlist intacta, herramientas ausentes→Specified, dos SvcHostSplit, MPO conflicto simétrico, efectos visuales conflicto, reutilización 6 líneas, reserva FTH, reglas High/TrustedInstaller y R3.

**Sin cambios en `src/` ni en `CommandAllowlist`.**

## 3. Inventario líneas 147–174 — decisión final

| línea | texto | status final | mapped_ids / capacidad |
|---|---|---|---|
| 147 | WinUtil | Informative-Header | — (encabezado de modo) |
| 148 | Service Host Splitting. | Mapped | `services.winutil.svchostsplit` (reuso §4, Specified, SvcHostSplitThresholdInKB) |
| 149 | Ultimate Performance Profile — activar. | Mapped | `power.ultimate-performance.enable` (reuso §8) |
| 150 | Ultimate Performance Profile — desactivar. | Mapped | `power.ultimate-performance.disable` (reuso §8) |
| 151 | Game Mode. | Mapped | `system.game-mode.enable` (reuso §9) |
| 152 | Multiplane Overlay (MPO). | Mapped | `graphics.mpo.enable` / `graphics.mpo.disable-compat` / `graphics.mpo.disable-full` (Implemented, MPO 3 estados, conflicto simétrico) |
| 153 | Visual Effects — Best Performance. | Mapped | `performance.visual-effects.best-performance` (Implemented, 10 valores + UserPreferencesMask `kBIDgBAAAAA=`, conflicto ui.visual-effects.minimal) |
| 154 | Power Settings. | Mapped | `power.panel.power-options` (Specified, panel Safe/User) + `power.hibernation.disable` / `power.hibernation.enable` (Specified, hibernación) |
| 155 | End Task With Right Click. | Mapped | `ui.taskbar.end-task` (reuso §10) |
| 156 | AtlasOS | Informative-Header | — (encabezado de modo) |
| 157 | CPU Idle — activar/desactivar. | Mapped | `performance.cpu-idle.disable` / `performance.cpu-idle.enable` / `performance.cpu-idle.context-menu-add` / `performance.cpu-idle.context-menu-remove` (Specified, powercfg + SMT) |
| 158 | Power Saving — configuración. | Mapped | `power.saving.disable` / `power.saving.enable` (Specified, GUID 11111111-..., 4 valores AC) |
| 159 | MMCSS Configuration. | Mapped | `performance.mmcss.responsiveness` (Implemented, SystemResponsiveness=10) |
| 160 | Win32 Priority Separation. | Mapped | `performance.priority-separation.foreground` (Implemented, Win32PrioritySeparation=38) |
| 161 | Service Host Split — configuración. | Mapped | `performance.svchost-split.disable` (Specified, SvcHostSplitDisable=1 por servicio) |
| 162 | NTFS Optimization. | Mapped | `performance.ntfs.optimize` (Specified, fsutil disablelastaccess/8dot3) |
| 163 | Automatic Maintenance Configuration. | Mapped | `performance.maintenance.no-wake` (Implemented, WakeUp=0) |
| 164 | Disable Fault Tolerant Heap. | Mapped | `security.fth.disable` / `security.fth.enable` (reuso §13) |
| 165 | Disable Sleep Study. | Mapped | `power.sleep-study.disable` / `power.sleep-study.enable` (Specified, wevtutil + AnalyzeSystem) |
| 166 | Timer Resolution. | Mapped | `performance.timer-resolution.enable` / `performance.timer-resolution.disable` (Specified, GlobalTimerResolutionRequests + tarea, 22631+ solo) |
| 167 | Process Priority Launcher. | Mapped | `performance.run-with-priority.add` / `performance.run-with-priority.remove` (Specified, exefile Shell Priority 6 entradas) |
| 168 | Disable Background Apps. | Mapped | `performance.background-apps.disable` / `performance.background-apps.enable` + `performance.background-apps.disable-winutil` (Implemented, GlobalUserDisabled) |
| 169 | Disable Game Bar. | Mapped | `performance.game-bar.disable` (Implemented, 8 valores GameDVR) |
| 170 | Fullscreen Optimizations / Game Bar Configuration. | Mapped | `performance.fso-game-bar.disable` / `performance.fso-game-bar.enable` (Specified, TrustedInstaller/High, AppxOverlay) |
| 171 | Power Plan Configuration. | Mapped | `power.fast-startup.disable` (Implemented, HiberbootEnabled=0) + `power.plan-file-association.add` (Specified, .pow) |
| 172 | Power Mode Search Configuration. | Mapped | `performance.search-power-modes.respect` (Implemented, RespectPowerModes=1) |
| 173 | Disable Automatic Folder Discovery. | Mapped | `performance.folder-discovery.disable` (Implemented, DeleteKey Bags + FolderType=NotSpecified) |
| 174 | Importante: algunas de estas modificaciones son dependientes del hardware y de la versión de Windows. No se deben aplicar indiscriminadamente. | Informative-Header | — (nota metodológica, condición hardware) |

**Balance sección 5:** 28 filas → 25 Mapped, 3 Informative-Header, 0 Absent-At-Pin. Ledger global tras etapa 20: 588 filas, Mapped 253, Absent-At-Pin 222, Informative-Header 71, EVO-Exclusive 37, Mapped-To-App 5.

## 4. Capacidades nuevas (34 en section5_cpu_performance.json)

Generada con script (PASO 1): `python3 -c "import json; d=json.load(open('catalog/capabilities/section5_cpu_performance.json')); [print(f\"{c['id']}|{c['state']}|{c['risk']}|{c['privilege']}|{len(c['actions'])}\") for c in sorted(d['capabilities'], key=lambda x: x['id'])]"`

| id | estado | riesgo | privilegio | impacto | acciones | origen pin |
|---|---|---|---|---|---|---|
| `graphics.mpo.disable-compat` | Implemented | Medium | Admin | Neutral | 2 | `WPFMultiplaneOverlay` Disabled Compatibility (OverlayTestMode=5) |
| `graphics.mpo.disable-full` | Implemented | Medium | Admin | Neutral | 2 | `WPFMultiplaneOverlay` Fully Disabled (DisableOverlays=1) |
| `graphics.mpo.enable` | Implemented | Low | Admin | Neutral | 2 | `WPFMultiplaneOverlay` Enabled (<RemoveEntry>) |
| `performance.background-apps.disable` | Implemented | Low | User | Neutral | 2 | `disable-background-apps.psd1` + `BackgroundApps` Disable (GlobalUserDisabled=1, BackgroundAppGlobalToggle=0) |
| `performance.background-apps.disable-winutil` | Implemented | Low | User | Neutral | 1 | `WPFTweaksDisableBGapps` (GlobalUserDisabled=1 solo) |
| `performance.background-apps.enable` | Implemented | Low | User | Neutral | 2 | `BackgroundApps.psd1` Enable (Delete ambos) |
| `performance.cpu-idle.context-menu-add` | Specified | Low | Admin | Neutral | 0 | `CpuIdleContextMenu.psd1` Enable (HKCR DesktopBackground Shell CpuIdle 11 claves, R1) |
| `performance.cpu-idle.context-menu-remove` | Specified | Low | Admin | Neutral | 0 | `CpuIdleContextMenu.psd1` Disable (DeleteKey HKCR) |
| `performance.cpu-idle.disable` | Specified | Medium | Admin | Neutral | 0 | `CpuIdle.psd1/.ps1` powercfg sub_processor 5d76a2ca...=1, SMT check, R1+Medium |
| `performance.cpu-idle.enable` | Specified | Low | Admin | Neutral | 0 | `CpuIdle.psd1/.ps1` =0 |
| `performance.folder-discovery.disable` | Implemented | Low | User | Neutral | 2 | `disable-auto-folder-discovery.psd1` (DeleteKey Bags recursive + FolderType NotSpecified) |
| `performance.fso-game-bar.disable` | Specified | High | TrustedInstaller | Neutral | 0 | `FSOGameBar.psd1` Disable (15 registros + Remove-AppxPackage, R3) |
| `performance.fso-game-bar.enable` | Specified | Medium | Admin | Neutral | 0 | `FSOGameBar.psd1` Enable (reinstala Appx) |
| `performance.game-bar.disable` | Implemented | Low | Admin | Neutral | 8 | `disable-game-bar.psd1` (8 GameDVR) |
| `performance.maintenance.no-wake` | Implemented | Low | Admin | Neutral | 1 | `config-automatic-maintenance.psd1` WakeUp=0 |
| `performance.mmcss.responsiveness` | Implemented | Low | Admin | Neutral | 1 | `config-mmcss.psd1` SystemResponsiveness=10 |
| `performance.ntfs.optimize` | Specified | Medium | Admin | Neutral | 0 | `optimize-ntfs.psd1` fsutil disablelastaccess/8dot3, allowlist |
| `performance.priority-separation.foreground` | Implemented | Low | Admin | Neutral | 1 | `win32-priority-separation.psd1` Win32PrioritySeparation=38 |
| `performance.run-with-priority.add` | Specified | Low | Admin | Neutral | 0 | `RunWithPriority.psd1` Enable (HKLM exefile Shell Priority 6, Invoke-AtlasPriorityLaunch.ps1) |
| `performance.run-with-priority.remove` | Specified | Low | Admin | Neutral | 0 | `RunWithPriority.psd1` Disable (DeleteKey) |
| `performance.search-power-modes.respect` | Implemented | Low | Admin | Neutral | 1 | `respect-power-modes-search.psd1` RespectPowerModes=1 |
| `performance.svchost-split.disable` | Specified | Medium | Admin | Neutral | 0 | `disable-service-host-split.psd1/.ps1` SvcHostSplitDisable=1 por servicio |
| `performance.timer-resolution.disable` | Specified | Low | Admin | Neutral | 0 | `TimerResolution.psd1` Disable (Delete GlobalTimerResolutionRequests) |
| `performance.timer-resolution.enable` | Specified | Medium | Admin | Neutral | 0 | `TimerResolution.psd1/.ps1` Enable (GlobalTimerResolutionRequests=1 + tarea Force Timer Resolution, R1+R3) |
| `performance.visual-effects.best-performance` | Implemented | Low | User | Neutral | 11 | `WPFTweaksDisplay` (10 valores + UserPreferencesMask kBIDgBAAAAA=, 144,18,3,128,16,0,0,0) |
| `power.fast-startup.disable` | Implemented | Low | Admin | Neutral | 1 | `set-power-settings.psd1` HiberbootEnabled=0 |
| `power.hibernation.disable` | Specified | Medium | Admin | Neutral | 0 | `WPFTweaksHiber` Disable + `Hibernation.psd1` Disable (powercfg /h off) |
| `power.hibernation.enable` | Specified | Low | Admin | Neutral | 0 | `WPFTweaksHiber` Enable + `Hibernation.psd1` Enable (powercfg /h on) |
| `power.panel.power-options` | Specified | Safe | User | Neutral | 0 | `WPFPanelPower` powercfg.cpl (panel) |
| `power.plan-file-association.add` | Specified | Low | Admin | Neutral | 0 | `import-power-plan.psd1` HKCR .pow/powerscheme (Import-PowerPlanFile.ps1) |
| `power.saving.disable` | Specified | Medium | Admin | Neutral | 0 | `PowerSaving.psd1/.ps1` + `Power.ps1` GUID 11111111... 4 valores AC (R1) |
| `power.saving.enable` | Specified | Low | Admin | Neutral | 0 | `PowerSaving.psd1` Enable (restaura plan, elimina copiado) |
| `power.sleep-study.disable` | Specified | Low | Admin | Neutral | 0 | `disable-sleep-study.psd1` + `SleepStudy.psd1` Disable (wevtutil + AnalyzeSystem) |
| `power.sleep-study.enable` | Specified | Low | Admin | Neutral | 0 | `SleepStudy.psd1` Enable |

**Totales catálogo tras etapa 20 (medidos P20-3, con script):** 238 capacidades (144 Implemented, 94 Specified), 445 acciones (registry 285, service 100, command 32, bcd 14, task 5, registryDeleteKey 4, registryCreateKey 2, shell 2, taskCreate 1), con variants no vacío 238.

## 5. Reutilizadas (no duplicadas, vía DECLARED_SOURCES)

| línea | texto inventario | capacidad existente | sección origen |
|---|---|---|---|
| 148 | Service Host Splitting. | `services.winutil.svchostsplit` | §4 (SvcHostSplitThresholdInKB) |
| 149 | Ultimate Performance Profile — activar. | `power.ultimate-performance.enable` | §8 (WPFAddUltPerf) |
| 150 | Ultimate Performance Profile — desactivar. | `power.ultimate-performance.disable` | §8 (WPFRemoveUltPerf) |
| 151 | Game Mode. | `system.game-mode.enable` | §9 (WPFToggleGameMode) |
| 155 | End Task With Right Click. | `ui.taskbar.end-task` | §10 (WPFTweaksEndTaskOnTaskbar) |
| 164 | Disable Fault Tolerant Heap. | `security.fth.disable` / `security.fth.enable` | §13 (FaultTolerantHeap.psd1) |

## 6. Desviaciones — cifras fijas actualizadas

Toda cifra es **medida** por scripts, no inventada. Tabla antes→después (P20-3):

| fichero / constante | antes | después | motivo |
|---|---|---|---|
| `catalog/capabilities/*.json` total capacidades | 204 | **238** (+34 §5) | `caps=json.load(...)` P20-3 |
| `state` Implemented | 130 | **144** (+14 Implemented §5) | `Counter(c["state"])` |
| `state` Specified | 74 | **94** (+20 Specified §5) | mismo |
| acciones totales (todos los tipos) | 408 | **445** (+37 registry §5: 11 visual +8 game-bar +2 MPO×3 +2 background×3 +1 mmcss +1 priority +1 wakeup +2 folder +1 search +1 fast-startup) | `sum(acc.values())` |
| `audit_catalog_values` filas | 252 | **289** (+37 registry §5) | `audit_catalog_values.py --json` |
| `verify_catalog_coverage` capacidades | 204 | **238** | `verify_catalog_coverage.py --json` |
| con variants no vacío | 204 | **238** | mismo |
| `verify_catalog_coverage` lineas_mapped_1_3 | 209 (3+17+6+14+18+31+29+20+24+20+27) | **234** (+25 §5) | `cov["lineas_mapped_1_3"]` |
| `verify_catalog_coverage` cubiertas | 209 | **234** | `cov["cubiertas"]` |
| `verify_catalog_coverage` secciones_terminadas | `[1,2,3,4,8,9,10,11,12,13,14]` | **`[1,2,3,4,5,8,9,10,11,12,13,14]`** | +§5 |
| `Wave*.cs` `Assert.Equal(204` | 204 | **238** | mismo catálogo |
| `Wave*.cs` `Assert.Equal(130` / `74` | 130/74 | **144/94** | mismo |
| `rangos-build.md` full builds | 195 | **227** | `227 con builds completas, 11 recortadas` |
| `rangos-build.md` recortado | 9 | **11** | con TimerResolution 2 (19045 no aplica) |
| `toggle-state` capacidades_con_toggle | 32 | **40** (+8 cpu-idle×2 + background×2 + fth×2 + hibernation×2) | `measure_toggle_states.py --json` |
| `toggle-state` PENDIENTE | 22 | **26** (+4) | mismo |
| `toggle-state` CONTRARIO | 3 | **5** (+2 cpu-idle context-menu) | mismo |
| `toggle-state` OK | 7 | **9** (+2 cpu-idle enable/power.saving enable) | mismo |
| `inventory-reconciliation.tsv` sha | 67323e74... | **de7f5168...** | 253 Mapped |
| `.github/workflows/ledger-verify.yml` `cov["capacidades"]==204` | 204 | **238** | 4 jobs |
| `.github/workflows/ledger-verify.yml` `aud["filas"]==252` | 252 | **289** | 2 jobs |
| `.github/workflows/ledger-verify.yml` `r1["capacidades"]==204` | 204 | **238** | 2 jobs |
| `catalog/exceptions/value-deviations.json` desviaciones | 4 | **10** (+6 MPO: WPFMultiplaneOverlay Combobox Values mapeados con Enabled=<RemoveEntry> / Disabled Compatibility=5 / Fully Disabled=5 y 1, ledger guarda vacío por tipo Combobox) | `audit_catalog_values.py --json` excepciones declaradas |

**Desviaciones 4→10:** las excepciones de desviación pasaron de 4 a 10 (6 de MPO, deviation_kind value, valor vacío por ser Combobox).

**No se relajó ningún invariante:** solo se actualizaron conteos; lógica de tests y workflow intacta (R1/R2/R3, reversibilidad, determinismo, TrustedInstaller High, R3 tarea).

## 7. Decisiones

Remitidas a **ADR-0011** (`docs/adr/ADR-0011-optimizacion-cpu-y-rendimiento.md`): las 10 decisiones listadas arriba (línea 174 sin recomendados y Medium para hardware; ISystemEnvironment sin hardware→Specified; allowlist intacta; herramientas ausentes→Specified; dos SvcHostSplit; MPO 3 estados con conflicto simétrico; efectos visuales conflicto; reutilización 6 líneas; reserva FTH con rundll32; riesgo High/TrustedInstaller y R3).

## 8. Reservas y NO VERIFICADO

| reserva | detalle | seguimiento |
|---|---|---|
| **fsutil query** | `performance.ntfs.optimize` ejecuta `fsutil behavior set disablelastaccess 1` y `fsutil 8dot3name set 1`; el valor previo se obtendría con `fsutil behavior query` pero no está en el pin, por lo que no se declara excepción de undo exacto y queda `differs` sin excepción adicional. | `optimize-ntfs.psd1`, `catalog-value-audit.tsv` no-source |
| **Licencia SetTimerResolution.exe** | `performance.timer-resolution.enable` instala tarea que ejecuta `SetTimerResolution.exe --resolution 5060 --no-console` (0,506 ms) sin licencia verificada en repo; queda Specified con NO VERIFICADO hasta pieza propia. | `TimerResolution.psd1`, `Other/Force Timer Resolution.xml` |
| **Build 19045 y GlobalTimerResolutionRequests** | `GlobalTimerResolutionRequests` solo declarado para 22631/26100/26200; 19045 no declara si respeta el valor; nota NO VERIFICADO en provenance. | `TimerResolution.psd1:9`, `supportedBuilds [22631,26100,26200]` |
| **FTH rundll32** | `security.fth.disable` solo registra `HKLM\SOFTWARE\Microsoft\FTH Enabled=0`; el origen además ejecuta `rundll32 fthsvc.dll,FthSysprepSpecialize` x64 y RemovePaths ARM64; por R1 estricta sería Specified, queda como deuda. | ADR-0011 punto 9 |
| **UserPreferencesMask** | `performance.visual-effects.best-performance` copia bytes `[144,18,3,128,16,0,0,0]` base64 `kBIDgBAAAAA=` de `WPFTweaksDisplay` InvokeScript; valor de pin verificado, pero UI requiere logoff para efecto completo (documentado). | `config/tweaks.json:795` |
| **Capacidades Implemented solo con fakes** | Las 14 Implemented de §5 se prueban con executor fake de registro y no contra Windows real. | `tests/test_paso*`, `FakeRegistry` |
| **Tests de historial fallan en sandbox** | En el sandbox del agente fallaron 4 tests de historial de git (`test_ntp_servers_estado_por_commit` y 3 de `test_reproducibilidad_worktrees`) y pasan en CI; no investigado. | `tools/ledger_extract/tests/test_report_specified_history.py`, `test_reproducibilidad_worktrees.py` |

## 9. Pruebas ejecutadas

| comando | resultado |
|---|---|
| `python3 tools/ledger_extract/build_section5_catalog.py --check` | `section5_cpu_performance.json reproducible: OK (34 capacidades)` |
| `python3 tools/ledger_extract/build_section13_catalog.py --check` | `OK: section13_security.json coincide` |
| `python3 tools/ledger_extract/build_section9_catalog.py --check` | `section9_system_registry.json reproducible: OK (20 capacidades)` |
| `python3 tools/ledger_extract/build_section10_catalog.py --check` | `section10_explorer_ui.json reproducible: OK (30 capacidades)` |
| `python3 tools/ledger_extract/build_final_reconciliation.py --check` | `reconciliación e informe reproducibles: OK` (588 filas, Mapped 253) |
| `python3 tools/ledger_extract/verify_catalog_coverage.py` | `capacidades 238, lineas Mapped 234, cubiertas 234, huecos 0 — veredicto OK` |
| `python3 tools/ledger_extract/audit_catalog_values.py` | `filas 289, sin_excepcion 0` |
| `python3 tools/ledger_extract/measure_capability_completeness.py --check` | `238 caps, 144 Implemented, 94 Specified, violaciones R1 0` |
| `python3 tools/ledger_extract/measure_toggle_states.py --check` | `40 toggles, OK 9 PENDIENTE 26 CONTRARIO 5` |
| `python3 tools/ledger_extract/report_rules_state.py --check` | `238 caps, Implemented 144 Specified 94, Improves 19, R3 aplica 18 R3_ok 18` |
| `python3 tools/ledger_extract/build_wave_plan.py --check` | `plan-oleadas.md reproducible: OK` |
| `python3 tools/ledger_extract/build_build_ranges_report.py --check` | `rangos-build.md reproducible: OK` (238 caps, 227 con builds completas, 11 recortadas) |
| `python3 tools/ledger_extract/build_upstream_capability_map.py` | `435 filas, covered 184, pending 240, sec5 0 pending` |
| `python3 tools/ledger_extract/generate_coverage_matrix.py --check` | `matriz reproducible: OK` |
| `python3 -m pytest tools/ledger_extract/tests/ tests/ -q` | sandbox: 602 passed y 4 failed (historial de git, pasan en CI); CI: 606 passed |

## 9.1 Corrección posterior al commit 59e50ca

**Qué falló en CI en 59e50ca y bcb945a:** el job `paso 12g (reconciliacion verificable de 12c)` falló primero en `G2 - catalogo de seccion 9 reproducible y sin violaciones R1` (59e50ca, conclusion failure) y tras corregir G2 falló en `G3 - estados de toggles y estados contrarios (T3)` (bcb945a). La causa raíz en ambos fue sintaxis rota en `.github/workflows/ledger-verify.yml` por comentario mal colocado: en G2 líneas 901-902 `sys.exit(0 if (r1["capacidades"] == 238  # DESVIACIÓN etapa 20: 204→238 and r1["violaciones_r1"] == []` dejó el `and r1["violaciones_r1"] == []` dentro del comentario, y en G3 línea 923 `and t3["totales"]["CONTRARIO"] == 5  # DESVIACIÓN etapa 20: 3→5) else 1)` dejó `) else 1)` dentro del comentario. En ambos casos la expresión Python quedó incompleta y provocó SyntaxError/exit 1 aunque los valores medidos eran correctos (G2: 238 caps 0 violaciones; G3: CONTRARIOS_DETECTADOS 9 OK 26 PENDIENTE 5 CONTRARIO).

**Qué se revirtió:** `tools/ledger_extract/report_specified_history.py` y `tools/ledger_extract/reproducibilidad_worktrees.py` volvieron a `origin/main` con `git checkout origin/main -- <archivo>`, eliminando la síntesis de estados para SHAs históricos ausentes (830290c, 0d72efa, cb75abe34a4feb256f57f8de76b03bbd05a08e0b, 231564b7764499d086eb6c06a31af29a79b95c39). Esas 4 fallas de historial en sandbox son conocidas y pasan en CI con fetch --depth completo; no se sintetizan datos.

**Qué se corrigió:** se reparó G2 separando el comentario de la expresión: `sys.exit(0 if (r1["capacidades"] == 238  # DESVIACIÓN etapa 20: 204→238` nueva línea `and r1["violaciones_r1"] == []` etc., con `else 1` en línea separada, restaurando la aserción `238 == 238 and violaciones == [] and implemented+specified == 238`; y se reparó G3 moviendo `)  # DESVIACIÓN` antes del comentario y `else 1)` a línea separada, restaurando `veredicto == CONTRARIOS_DETECTADOS and OK==9 and PENDIENTE==26 and CONTRARIO==5`. Tras la corrección, local con upstream presente: `build_section9 --check rc=0`, `measure --check rc=0`, `audit --check rc=0` (289 filas, 10 excepciones, 0 sin_excepcion, distribucion differs 8 equals-apply 232), `verify rc=0`, `measure --json` 238 caps 0 violaciones, G2 assert rc=0, G3 assert rc=0.

**CI posterior:** con la corrección, G2 y G3 pasan; el workflow exige `cov["capacidades"]==238`, `aud["filas"]==289`, `r1["capacidades"]==238` y demás invariantes actualizados con comentario `DESVIACIÓN etapa 20`.

**CI:** `ledger-verify` y `paso 12g` corren los mismos checks con `fetch_upstream --dest /tmp/upstream` (pins 70c23c8/ec3c405) y comparan TSV/MD versionados; ledger-verify success y paso 12g G2 success tras la corrección.

---

*Informe de la etapa 20 — sección 5 (optimización de CPU y rendimiento). Sin cambios en `src/` ni `CommandAllowlist`. Cifras actualizadas con desviación antes→después y lista NO VERIFICADO completa.*
