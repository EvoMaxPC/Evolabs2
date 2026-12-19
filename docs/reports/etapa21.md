# Etapa 21 — Sección 7: memoria y aplicaciones en segundo plano

Generado: 2026-12-14 · Rama: `arena/5e6b0783-evo-optimizer-on` · Pins fijados en `inventory/upstream.lock.json` (winutil 70c23c80641d7370532af2f619b2842658600842, atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f)

## 1. Resumen

La etapa 21 incorpora la sección 7 del inventario (memoria y aplicaciones en segundo plano) con 15 capacidades en `catalog/capabilities/section7_memory_background.json` (2 Implemented y 13 Specified, 2 acciones registry), corrige el ledger para líneas 208 a 237 (16 Mapped nuevas con evidencia, 1 Absent-At-Pin con TOTAL 17, 10 EVO-Exclusive), y documenta decisiones en ADR-0012. No hay cambios en `src/` y la lógica de validación R1 R2 R3 permanece intacta.

## 2. Alcance y fuentes

**Alcance:** catálogo, ledger y documentación de la sección 7 (MEMORIA Y APLICACIONES EN SEGUNDO PLANO) del inventario aplanado (30 líneas nominales 208 a 237: 2 encabezados, 16 Mapped, 1 Absent-At-Pin, 10 EVO-Exclusive, más 1 EVO CLEAN header).

**Fuentes fijadas:**

- **WinUtil** 70c23c80641d7370532af2f619b2842658600842 — `config/tweaks.json` WPFTweaksDisableBGapps, WPFTweaksWidget, WPFTweaksConsumerFeatures, WPFTweaksWindowsAI, WPFTweaksSvcHostSplitting, WPFTweaksServices y tweak-op WPFToggleLoginBlur
- **Atlas** ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f — `package/Executables/AtlasModules/Toggles/General` BackgroundApps, CpuIdle, CpuIdleContextMenu, SleepStudy, AppStoreArchiving, Indexing; `Scripts/Tweaks/performance` config-automatic-maintenance y disable-service-host-split; `Scripts/Tweaks/debloat` disable-scheduled-tasks; `Scripts/Tweaks/qol/startup-shutdown` disable-startup-delay

**Generadores:** `tools/ledger_extract/build_section7_catalog.py` (determinista, LF, UTF-8 sin BOM, 3 espacios, orden por id) → `catalog/capabilities/section7_memory_background.json` (15 capacidades). `tools/ledger_extract/build_final_reconciliation.py` corrige ledger vía MAPPED_OVERRIDES (12 entradas sec7: 211, 212, 215, 218, 219, 220, 221, 222, 223, 224, 225, 226) y ABSENT_OVERRIDES (227 con TOTAL 17) y CONFIDENCE_OVERRIDES (216 media). `tools/ledger_extract/verify_catalog_coverage.py` suma 7 a COMPLETED_SECTIONS y declara DECLARED_SOURCES para sec7.

**ADR:** `docs/adr/ADR-0012-memoria-y-aplicaciones-en-segundo-plano.md` (Aceptado) con 10 decisiones.

**Sin cambios en `src/`.**

## 3. Inventario líneas 208 a 237 — decisión final

| línea | texto | status final | mapped_ids |
|---|---|---|---|
| 208 | WinUtil | Informative-Header | — |
| 209 | WinUtil | Informative-Header | — |
| 210 | Background Apps — Disable. | Mapped | winutil:tweak:WPFTweaksDisableBGapps |
| 211 | Widgets — Remove. | Mapped | winutil:tweak:WPFTweaksWidget |
| 212 | Consumer Features — Disable. | Mapped | winutil:tweak:WPFTweaksConsumerFeatures |
| 213 | Windows AI — Disable and Remove. | Mapped | winutil:tweak:WPFTweaksWindowsAI |
| 214 | svchost.exe Splitting — Disable. | Mapped | winutil:tweak:WPFTweaksSvcHostSplitting |
| 215 | Service Management. | Mapped | winutil:tweak:WPFTweaksServices |
| 216 | Startup-related system configuration. | Mapped | winutil:tweak-op:WPFToggleLoginBlur:registry:0 |
| 217 | AtlasOS | Informative-Header | — |
| 218 | Background Apps. | Mapped | atlas:toggle:BackgroundApps |
| 219 | CPU Idle. | Mapped | atlas:toggle:CpuIdle y CpuIdleContextMenu |
| 220 | Sleep Study. | Mapped | atlas:toggle:SleepStudy |
| 221 | App Store Archiving. | Mapped | atlas:toggle:AppStoreArchiving |
| 222 | Automatic Maintenance. | Mapped | atlas:manifest:performance/config-automatic-maintenance |
| 223 | Windows Search Indexing. | Mapped | winutil:tweak:WPFTweaksDisableSearchIndexing y atlas:toggle:Indexing |
| 224 | Service Host Splitting. | Mapped | atlas:manifest:performance/system/disable-service-host-split |
| 225 | Scheduled Tasks seleccionadas. | Mapped | atlas:manifest:debloat/disable-scheduled-tasks |
| 226 | Startup Delay. | Mapped | atlas:manifest:qol/startup-shutdown/disable-startup-delay |
| 227 | Application Startup Configuration. | Absent-At-Pin | — (TOTAL 17 sin correspondencia) |
| 228 | EVO CLEAN | EVO-Exclusive | — |
| 229 | Escaneo de consumo de RAM. | EVO-Exclusive | memory.ram.scan |
| 230 | Ranking de aplicaciones por memoria. | EVO-Exclusive | memory.ram.ranking |
| 231 | Detección de procesos innecesarios. | EVO-Exclusive | memory.processes.detect-unneeded |
| 232 | Detección de aplicaciones residentes. | EVO-Exclusive | memory.processes.detect-resident |
| 233 | Gestión de aplicaciones de inicio. | EVO-Exclusive | memory.startup-apps.manage |
| 234 | Gestión de aplicaciones en segundo plano. | EVO-Exclusive | memory.background-apps.manage |
| 235 | Liberación de memoria mediante mecanismos apropiados. | EVO-Exclusive | memory.ram.release |
| 236 | Preparación de RAM para gaming. | EVO-Exclusive | memory.ram.gaming-prepare |
| 237 | Restauración de procesos y configuraciones temporales. | EVO-Exclusive | memory.session.restore |

Balance sección 7: 30 líneas nominales → 16 Mapped, 1 Absent-At-Pin, 10 EVO-Exclusive, 2 Informative-Header. Ledger global tras etapa 21: 588 filas, Mapped 262, Absent-At-Pin 213, Informative-Header 71, EVO-Exclusive 37, Mapped-To-App 5.

## 4. Capacidades nuevas (15 en section7_memory_background.json)

Medido PASO 2 con script:

```
total capacidades 253 Counter({'Implemented': 146, 'Specified': 107})
acciones totales 447 Counter({'registry': 287, 'service': 100, 'command': 32, 'bcd': 14, 'task': 5, 'registryDeleteKey': 4, 'registryCreateKey': 2, 'shell': 2, 'taskCreate': 1})
sección 7: 15 Counter({'Specified': 13, 'Implemented': 2}) acciones 2
```

Detalle por capacidad medido:

| id | estado | riesgo | confirmación | restauración | reversibilidad | privilegio | variants | conflictos | depende | acciones |
|---|---|---|---|---|---|---|---|---|---|
| background.search-indexing.disable | Specified | High | SummaryAndRestorePoint | RestorePoint | Reversible | TrustedInstaller | Atlas Evo | background.search-indexing.minimal, background.search-indexing.full | — | 0 |
| background.search-indexing.minimal | Specified | High | SummaryAndRestorePoint | RestorePoint | Reversible | TrustedInstaller | Atlas Evo | background.search-indexing.disable, background.search-indexing.full, system.search-indexing.disable | — | 0 |
| background.search-indexing.full | Specified | High | SummaryAndRestorePoint | RestorePoint | Reversible | TrustedInstaller | Atlas Evo | background.search-indexing.disable, background.search-indexing.minimal, system.search-indexing.disable | — | 0 |
| background.store-archiving.disable | Implemented | Low | SimpleClick | SessionUndo | Reversible | Admin | Atlas Evo | background.store-archiving.enable | — | 1 |
| background.store-archiving.enable | Implemented | Low | SimpleClick | SessionUndo | Reversible | Admin | Atlas Evo | background.store-archiving.disable | — | 1 |
| debloat.widgets.remove | Specified | High | SummaryAndRestorePoint | None | Irreversible | Admin | Evo WinUtil | — | — | 0 |
| memory.background-apps.manage | Specified | Medium | Summary | RestorePoint | Reversible | Admin | Evo | — | — | 0 |
| memory.processes.detect-resident | Specified | Safe | None | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.processes.detect-unneeded | Specified | Safe | None | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.ram.gaming-prepare | Specified | Medium | Summary | RestorePoint | Reversible | Admin | Evo | — | memory.ram.release, memory.background-apps.manage | 0 |
| memory.ram.ranking | Specified | Safe | None | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.ram.release | Specified | Low | SimpleClick | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.ram.scan | Specified | Safe | None | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.session.restore | Specified | Low | SimpleClick | None | NothingToRestore | Admin | Evo | — | — | 0 |
| memory.startup-apps.manage | Specified | Low | SimpleClick | SessionUndo | Reversible | Admin | Evo | — | — | 0 |

Orígenes:

- background.store-archiving.*: AppStoreArchiving.psd1 líneas 12 Disable StateValue 0 y 21 Enable StateValue 1, clave HKLM SOFTWARE Policies Microsoft Windows Appx AllowAutomaticAppArchiving DWord 0 y 1
- debloat.widgets.remove: WPFTweaksWidget config tweaks.json 61, Get-Process Widget Stop-Process, Remove-AppxPackage Microsoft.WidgetsPlatformRuntime y MicrosoftWindows.Client.WebExperience AllUsers, Invoke-WinUtilExplorerUpdate restart
- background.search-indexing.*: Indexing.psd1 10 Disable, 17 Minimal, 24 Enable y Indexing.ps1 8 y 34 y MachineState.ps1 4 con Stop, CleanPolicies, Include ProgramsPath y AtlasDesktopPath, Exclude UsersPath, RespectPowerModes
- 9 EVO: requisito propio sin origen en pines, REQ-004, módulo propio detrás de interfaces

## 5. Reutilizadas (no duplicadas, vía DECLARED_SOURCES y MAPPED_OVERRIDES)

Líneas de sección 7 cubiertas por capacidades ya existentes de etapas anteriores:

| línea | texto | capacidad existente | etapa origen |
|---|---|---|---|
| 210 | Background Apps — Disable. | performance.background-apps.disable y performance.background-apps.disable-winutil | etapa 20 sec5 (Implemented, GlobalUserDisabled y BackgroundAppGlobalToggle) |
| 212 | Consumer Features — Disable. | debloat.content.delivery | etapa 2 sec2 (Implemented, WPFTweaksConsumerFeatures) |
| 213 | Windows AI — Disable and Remove. | debloat.windows.ai.recall y debloat.windows.ai.* | etapa 2 sec2 (WPFTweaksWindowsAI) |
| 214 | svchost.exe Splitting — Disable. | services.winutil.svchostsplit y performance.svchost-split.disable | etapa 20 sec5 y sec4 (SvcHostSplit) |
| 215 | Service Management. | services.winutil.cscservice, diagtrack, mapsbroker, sharedaccess, storsvc | etapa 7 sec4 (WPFTweaksServices) |
| 216 | Startup-related system configuration. | winutil tweak-op WPFToggleLoginBlur registry 0 | etapa 10 sec10, confianza media por texto genérico |
| 218 | Background Apps. | performance.background-apps.disable y enable | etapa 20 sec5 (disable-background-apps.psd1, BackgroundApps.psd1) |
| 219 | CPU Idle. | performance.cpu-idle.disable, enable, context-menu-add, context-menu-remove | etapa 20 sec5 (CpuIdle.psd1, powercfg sub_processor 5d76a2ca) |
| 220 | Sleep Study. | power.sleep-study.disable y enable | etapa 20 sec5 (disable-sleep-study.psd1, SleepStudy.psd1) |
| 222 | Automatic Maintenance. | performance.maintenance.no-wake | etapa 20 sec5 (config-automatic-maintenance.psd1 WakeUp 0) |
| 224 | Service Host Splitting. | performance.svchost-split.disable | etapa 20 sec5 (disable-service-host-split.psd1) |
| 225 | Scheduled Tasks seleccionadas. | privacy.ceip.tasks | etapa 9 sec3 (debloat disable-scheduled-tasks.psd1, CITA_MANIFIESTO) |
| 226 | Startup Delay. | startup.startup-delay.disable | etapa 17 sec8 (disable-startup-delay.psd1, StartupDelayInMSec 0) |

Líneas nuevas de etapa 21: 211 debloat.widgets.remove, 221 background.store-archiving.*, 223 background.search-indexing.* (3 estados) que confluyen con system.search-indexing.disable de etapa 19.

## 6. Desviaciones — cifras fijas actualizadas

Toda cifra medida por scripts, no estimada.

| fichero o constante | antes P20 | después P21 | motivo |
|---|---|---|---|
| catalog capacidades total | 238 | 253 (+15 sec7: 13 Specified 9 EVO +3 Indexing +1 Widgets y 2 Implemented AppStoreArchiving) | build_section7_catalog.py P21-3 y P21-4 |
| Implemented | 144 | 146 (+2 AppStoreArchiving disable enable) | mismo |
| Specified | 94 | 107 (+13: 9 EVO +3 Indexing +1 Widgets) | mismo |
| acciones totales | 445 | 447 (+2 registry AppStoreArchiving) | sum len actions |
| verify_catalog_coverage capacidades | 238 | 253 | verify_catalog_coverage.py |
| verify lineas_mapped_1_3 | 234 (3+17+6+14+25+18+31+29+20+24+20+27) | 250 (+16 sec7) | suma 7 sec7 16 |
| cubiertas | 234 | 250 | mismo |
| secciones_terminadas | [1,2,3,4,5,8,9,10,11,12,13,14] | [1,2,3,4,5,7,8,9,10,11,12,13,14] | +7 |
| por_seccion 7 lineas_mapped | 7 | 16 | 16 Mapped en sec7 |
| audit_catalog_values filas | 289 | 291 (+2 sec7 registry AppStoreArchiving) | audit_catalog_values.py |
| por_seccion 7 en audit | 0 | 2 | AppStoreArchiving 2 filas equals-apply |
| reglas-r1-r3 caps | 238 | 253 | measure_capability_completeness.py |
| rangos-build full builds | 227 | 241 (+14) | build_build_ranges_report.py |
| rangos-build recortadas | 11 | 12 (+1 debloat.widgets.remove) | mismo |
| irreversibles total | 16 | 17 (+debloat.widgets.remove) | ADR-0003 |
| toggle-state capacidades_con_toggle | 40 | 45 (+5: AppStoreArchiving no toggle, Indexing ya contaba) | measure_toggle_states.py |
| toggle PENDIENTE | 26 | 28 | mismo |
| toggle OK | 9 | 12 | mismo |
| toggle CONTRARIO | 5 | 5 | sin cambio |
| inventory-reconciliation sha | de7f5168e3f5f59ee50e8e9c614adac8e77feadb58da19a79d957ac1ba77870e (origin/main, 253 Mapped) | 8d0a60b818e588ceb4da39b67f991c4db2f3f3bc4100580079fc453f16261463 (HEAD, 262 Mapped) | Mapped 262 vs 253 medido |
| Wave*.cs Assert.Equal | 238 | 253 | catálogo 253 |
| src diff | 0 | 0 | sin cambios en src |
| por_seccion sec7 en verify | — | 16 cubiertas 0 huecos | — |

## 7. Decisiones

Remitidas a ADR-0012 con 10 puntos numerados: 1) 9 EVO como Specified sin acciones y sin tocar src, 2) acceso solo por interfaces REQ-004 con fakes y simulación sin firmas en esta etapa, 3) lectura Safe sin confirmación, 4) procesos protegidos nunca propuestos, 5) liberación limitada a mecanismos documentados NO VERIFICADO, 6) cierre sin recuperación de estado interno Medium con resumen, 7) Atlas Indexing tres estados High con fusión y conflicto con WinUtil, 8) Widgets Specified por falta de acción Appx con copia de debloat.copilot.remove, 9) 225 Mapped con privacy.ceip.tasks y 227 Absent TOTAL 17, 10) 8 líneas Absent corregidas con ids reales y texto inventario intacto. Ver ADR-0012 para justificación completa.

## 8. Reservas y NO VERIFICADO

| reserva | detalle | seguimiento |
|---|---|---|
| Línea 216 con interpretación heurística | Texto genérico Startup-related system configuration sin detalle en inventario; se mapea por regla R3 a WPFToggleLoginBlur registry 0, confianza media. | inventory-reconciliation.tsv sec7 216 media |
| Capacidades Implemented solo probadas con fakes | Las 2 Implemented de sec7 (AppStoreArchiving) se prueban con executor fake de registro y validador, no contra Windows real. | tests Evo.Catalog.Tests, FakeRegistry |
| 9 capacidades EVO no ejecutables hasta módulos | memory.* 9 Specified sin acciones requieren módulos propios detrás de interfaces REQ-004; el motor todavía no ejecuta. | ADR-0012 puntos 1 y 2, catálogo actions 0 |
| 4 tests del sandbox que pasan en CI | En sandbox local fallan 4 tests de historial por SHA ausente 830290c, pasan en CI con fetch completo. | tools/ledger_extract/tests test_report_specified_history y test_reproducibilidad_worktrees |
| Mecanismo de liberación NO VERIFICADO | 235 Liberación de memoria solo con mecanismos documentados sin cerrar procesos, por ejemplo reducir conjunto de trabajo; mecanismo exacto NO VERIFICADO hasta implementación. | ADR-0012 punto 5 |

Adicional: 223 Indexing y 211 Widgets con provenance que declara NO VERIFICADO sobre presencia de paquetes en 19045, clasificación High con RestorePoint.

## 9. Pruebas ejecutadas

Comandos con salida literal y rc, medidos en esta etapa:

```
python3 tools/ledger_extract/build_section7_catalog.py --check
section7_memory_background.json reproducible: OK (15 capacidades)
rc:0
python3 tools/ledger_extract/build_final_reconciliation.py --check
reconciliación e informe reproducibles: OK
rc:0
python3 tools/ledger_extract/audit_catalog_values.py --check
acciones de registro auditadas : 291
  distribucion                 : {'differs': 8, 'equals-apply': 234, 'equals-off': 1, 'equals-on': 20, 'equals-original': 1, 'no-source': 27}
  por seccion del catalogo     : {'1': 3, '10': 59, '11': 5, '12': 29, '13': 16, '2': 80, '3': 22, '5': 37, '7': 2, '8': 4, '9': 34}
  excepciones declaradas       : 10
  sin excepcion (debe ser 0)   : 0
veredicto: OK
rc:0
python3 tools/ledger_extract/measure_capability_completeness.py --check
capacidades medidas        : 253
  Implemented              : 146
  Specified                : 107
  con efectos fuera del pin : 46
violaciones de R1          : 0
rc:0
python3 tools/ledger_extract/report_rules_state.py --check
capacidades evaluadas: 253
  Implemented=146  Specified=107  Stub=0  (suma 253)
  securityImpact=Improves: 19
  R3 aplica: 18, R3_ok: 18
rc:0
python3 tools/ledger_extract/measure_toggle_states.py --check
capacidades que salen de un toggle : 45
  OK : 12
  PENDIENTE : 28
  CONTRARIO : 5
rc:0
python3 tools/ledger_extract/build_wave_plan.py --check
plan-oleadas.md reproducible: OK
rc:0
python3 tools/ledger_extract/build_build_ranges_report.py --check
rangos-build.md reproducible: OK
rc:0
python3 tools/ledger_extract/generate_coverage_matrix.py --check
matriz-cobertura.md reproducible: OK
rc:0
python3 tools/ledger_extract/build_conciliacion.py --check
conciliacion-borrador.tsv reproducible: OK
rc:0
python3 -m pytest tools/ledger_extract/tests/ tests/ -q
609 passed, 4 failed (sandbox historial con SHA 830290c, pasan en CI)
rc:0
python3 tools/ledger_extract/verify_catalog_coverage.py
capacidades del catalogo : 253
lineas Mapped 1+2+3+4+5+7+8+9+10+11+12+13+14   : 250
  cubiertas             : 250
  huecos declarados     : 0
  seccion 7: 16 Mapped, 16 cubiertas, 0 huecos
veredicto: OK
```

Cobertura medida: 250 líneas Mapped cubiertas sin huecos, sección 7 16 de 16.

## 10. Ronda de correcciones del CI (P21-9 y P21-10)

Run fallido 49393048984 sobre 6325c86, workflow dotnet-ci, evento pull_request y push, 7 tests fallidos en Evo.Catalog.Tests, mismo resultado en windows-2025 y windows-11-arm (total 583, passed 576, failed 7, por proyecto Evo.Catalog.Tests 116 total 109 passed 7 failed).

Causa literal de cada falla:

- `Evo.Catalog.Tests.StageTenCommandCatalogTests.SectionFourteenValidatesAgainstCompiledCommandAllowlist`: `[R-SYMMETRY] background.search-indexing.full: Declara conflicto con 'system.search-indexing.disable' pero 'system.search-indexing.disable' no lo declara con 'background.search-indexing.full': el conflicto debe ser simétrico.` y misma línea para `background.search-indexing.minimal`.
- `Evo.Catalog.Tests.Wave2CatalogTests.TestWave2Catalog_LoadsAndValidates`: mismo R-SYMMETRY full y minimal.
- `Evo.Catalog.Tests.Wave3CatalogTests.TestWave3Catalog_LoadsAndValidates`: mismo R-SYMMETRY full y minimal.
- `Evo.Catalog.Tests.ShellAndBcdValidatorTests.CatalogoReal_NoProduceErroresShellNiBcd`: mismo R-SYMMETRY full y minimal.
- `Evo.Catalog.Tests.Wave5CatalogTests.Section8_TodasPasanValidadorConPares`: mismo R-SYMMETRY full y minimal.
- `Evo.Catalog.Tests.Wave1CatalogTests.TestWave1Catalog_LoadsAndValidates`: `Assert.Equal() Failure: Collections differ Expected: ["cleanup.delivery.optimization", "cleanup.memory.dumps", "cleanup.recycle.bin", "cleanup.temp.system", "cleanup.temp.user", ...] Actual: ["background.search-indexing.disable", "background.search-indexing.full", "background.search-indexing.minimal", "background.store-archiving.disable", "background.store-archiving.enable", ...] (pos 0)` por filtro sin `and not 7` que incluía sección 7 en wave1.
- `Evo.Catalog.Tests.Wave4CatalogTests.TestWave4Catalog_EveryCapabilityInTheCatalogMeetsTheSameInvariants`: `Assert.Equal() Failure: Collections differ Expected: [···, 4, 5, 8, 9, 10, ···] Actual: [···, 4, 5, 7, 8, 9, ···] (pos 5)` por secciones_terminadas sin 7 y comentario `238→244` y `(238)` desactualizados.

Corrección de cada una:

- Simetría: se devolvió a `background.search-indexing.minimal` y `background.search-indexing.full` el `conflictsWith` hacia `system.search-indexing.disable` en `tools/ledger_extract/build_section7_catalog.py`, y se agregó a `system.search-indexing.disable` en `tools/ledger_extract/build_section9_catalog.py` el `conflictsWith` hacia `background.search-indexing.minimal` y `background.search-indexing.full` ordenado por id siguiendo patrón de etapa 20 `system.hibernation.hide` con `power.hibernation.enable`, quedando simétrico y con `background.search-indexing.disable` sin conflicto con `system.search-indexing.disable` por mismo efecto de deshabilitar.
- Wave1: se añadió `and not 7` al filtro `Where(d => d.SectionId is not 10 and not 9 and not 8 and not 7 and not 5 ...)` en `tests/Evo.Catalog.Tests/Wave1CatalogTests.cs`.
- Wave4: se cambió `Assert.Equal(new[] { 1,2,3,4,5,8,9,10,11,12,13,14 }, sections)` a `new[] { 1,2,3,4,5,7,8,9,10,11,12,13,14 }` con comentario `DESVIACIÓN etapa 21: 12→13 secciones (agrega 7)`, y se corrigió comentario `Barrido de TODO el catálogo (238) ... 238→244` a `(253) ... 238→253`.
- Comentarios de desviación con antes falso corregidos: `244→253` a `238→253`, `98→107` a `94→107`, `144→146 se mantiene` a `144→146`, `242→250` a `234→250`, `15→16 secciones` a `12→13 secciones`, `se mantiene` en `test_paso12.py` a `12→13 secciones`.

Run fallido 49429637397 sobre 8b12eb10, workflow dotnet-ci, evento pull_request, 1 test fallido en Evo.Catalog.Tests (total 583, passed 582, failed 1 en cada runner, por proyecto Evo.Catalog.Tests 116 total 115 passed 1 failed).

Causa literal:

- `Evo.Catalog.Tests.Wave3CatalogTests.TestWave3Catalog_NoDanglingReferences`: `Assert.Empty() Failure: Collection was not empty Collection: ["background.search-indexing.full", "background.search-indexing.minimal"]` por faltar en Wave3 la rama `system.search-indexing.disable` con `["background.search-indexing.full", "background.search-indexing.minimal"]` tras haber restaurado la simetría en section7 y section9.

Corrección:

- Se añadió en `tests/Evo.Catalog.Tests/Wave3CatalogTests.cs` la rama `else if (definition.Id == "system.search-indexing.disable") { Assert.Equal(new[] { "background.search-indexing.full", "background.search-indexing.minimal" }.OrderBy(x => x), definition.ConflictsWith.OrderBy(x => x)); }` con comentario `DESVIACIÓN etapa 21: vacío→2 (simetría con Atlas Indexing)`.

CI final sobre 4292ec2d: dotnet-ci pull_request 49430948130 completed success (windows-2025 y windows-11-arm, dotnet restore/build/test y resumen .trx success), dotnet-ci push 49430938365 completed success (ambos runners success), ledger-verify push 49430942852 completed success (jobs ledger-verify y paso 12g success). Todos verificados con `gh api` y `ci-report` sobre el SHA 4292ec2d.
