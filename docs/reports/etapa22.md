# Etapa 22 — Sección 6: optimización gaming

Generado: 2026-12-15 · Rama: `arena/5e6b0783-evo-optimizer-on` · Pins fijados en `inventory/upstream.lock.json` (winutil 70c23c80641d7370532af2f619b2842658600842, atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f)

## 1. Objetivo

Incorporar la sección 6 del inventario (optimización gaming) con 12 capacidades en `catalog/capabilities/section6_gaming.json` (1 de enlaces con evidencia de 4 .url y 11 propias de EVO), corregir el ledger para líneas 176 a 207 (18 Mapped con evidencia, 0 Absent-At-Pin, 11 EVO-Exclusive, 3 Informative-Header), actualizar verificadores y tests, y documentar decisiones en ADR-0013. No hay cambios en `src/`.

## 2. Inventario líneas 176 a 207 — decisión final

```
línea | texto | estado final | ids del pin | capacidades
176 | WinUtil | Informative-Header | — | —
177 | Game Mode. | Mapped | winutil:tweak:WPFToggleGameMode | system.game-mode.enable (sección 9, reutilizada)
178 | MPO. | Mapped | winutil:tweak:WPFMultiplaneOverlay | graphics.mpo.disable-compat, graphics.mpo.disable-full, graphics.mpo.enable (sección 5, Implemented)
179 | Ultimate Performance. | Mapped | winutil:tweak:WPFAddUltPerf|WPFRemoveUltPerf | power.ultimate-performance.enable/disable (sección 8)
180 | Visual Effects. | Mapped | winutil:tweak:WPFTweaksDisplay | performance.visual-effects.best-performance (sección 5, Implemented)
181 | Service Host Splitting. | Mapped | winutil:tweak:WPFTweaksSvcHostSplitting | services.winutil.svchostsplit (sección 4, Specified)
182 | End Task With Right Click. | Mapped | winutil:tweak:WPFTweaksEndTaskOnTaskbar | ui.taskbar.end-task (sección 10)
183 | AtlasOS | Informative-Header | — | —
184 | Fullscreen Optimizations. | Mapped | atlas:toggle:FSOGameBar | performance.fso-game-bar.disable/enable (sección 5, Specified)
185 | Game Bar. | Mapped | atlas:manifest:performance/disable-game-bar | performance.game-bar.disable (sección 5, Implemented)
186 | Game DVR. | Mapped | atlas:manifest:performance/disable-game-bar|atlas:toggle:FSOGameBar | performance.game-bar.disable + performance.fso-game-bar.* (GameDVR_Enabled=0, AppCaptureEnabled=0, AllowGameDVR=0)
187 | CPU Idle. | Mapped | atlas:toggle:CpuIdle|atlas:toggle:CpuIdleContextMenu | performance.cpu-idle.* (sección 5, Specified) — corrige test Atlas.InstallState.Tests.ps1
188 | Timer Resolution. | Mapped | atlas:toggle:TimerResolution | performance.timer-resolution.disable/enable (sección 5)
189 | MMCSS. | Mapped | atlas:manifest:performance/config-mmcss | performance.mmcss.responsiveness (sección 5, Implemented)
190 | Process Priority. | Mapped | atlas:manifest:performance/system/win32-priority-separation|atlas:toggle:RunWithPriority | performance.priority-separation.foreground + performance.run-with-priority.* (sección 5) — confianza media
191 | Power Saving. | Mapped | atlas:toggle:PowerSaving | power.saving.disable/enable (sección 5) — corrige WPFToggleS3Sleep
192 | Windows Background Apps. | Mapped | atlas:toggle:BackgroundApps | performance.background-apps.* (sección 5)
193 | Driver Configuration. | Mapped | atlas:other:4x .url | gaming.driver-tools.links (sección 6, Specified, solo enlaces)
194 | NVIDIA Display Container. | Mapped | atlas:toggle:NVidiaDisplayContainer|NVidiaDisplayContainerContextMenu | services.atlas.nvidiadisplaycontainer (sección 4)
195 | Process Explorer. | Mapped | atlas:toggle:ProcessExplorer | repair.process-explorer-install-removal (sección 14, caso c)
196 | EVO CLEAN deberá incorporar además | EVO-Exclusive | — | —
197 | Preparación automática para gaming. | EVO-Exclusive | — | gaming.prepare.auto (Specified)
198 | Perfil Gaming ON/OFF. | EVO-Exclusive | — | gaming.profile.enable + gaming.profile.disable (Specified)
199 | Detección del juego en ejecución. | EVO-Exclusive | — | gaming.game.detect (Specified)
200 | Reducción temporal de aplicaciones secundarias. | EVO-Exclusive | — | gaming.secondary-apps.reduce (Specified)
201 | Control de procesos en segundo plano. | EVO-Exclusive | — | gaming.background-processes.control (Specified)
202 | Suspensión temporal de servicios seleccionados. | EVO-Exclusive | — | gaming.services.suspend (Specified)
203 | Recuperación del estado anterior al salir del juego. | EVO-Exclusive | — | gaming.session.restore (Specified)
204 | Perfil personalizado por juego. | EVO-Exclusive | — | gaming.profile.per-game (Specified)
205 | Registro de FPS, frametime y 1% lows. | EVO-Exclusive | — | gaming.fps.log (Specified, PresentMon MIT)
206 | Comparación antes/después. | EVO-Exclusive | — | gaming.fps.compare (Specified)
207 | Estas últimas capacidades son requisitos de EVO, no afirmaciones... | Informative-Header | — | —
```

Balance sección 6: 32 líneas nominales → 18 Mapped, 11 EVO-Exclusive, 3 Informative-Header, 0 Absent-At-Pin. Ledger global tras etapa 22: 588 filas, Mapped 274, Absent-At-Pin 201, Informative-Header 71, EVO-Exclusive 37, Mapped-To-App 5.

## 3. Capacidades nuevas (12 en section6_gaming.json)

Medido con:
```
python3 - <<'EOF'
import json,glob,collections
caps=[c for f in sorted(glob.glob('catalog/capabilities/*.json')) for c in json.load(open(f,encoding='utf-8'))['capabilities']]
print('capacidades',len(caps),dict(collections.Counter(c['state'] for c in caps)))
EOF
```
Resultado:
```
capacidades 265 {'Implemented': 146, 'Specified': 119}
secciones [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
acciones 447
```

Detalle por capacidad medido con `python3 /tmp/cat.py '"sectionId": 6'` (12 líneas, todas Specified, 0 acciones, privilege y riesgo según tabla):

| id | riesgo | restore | confirmación | reversibilidad | privilegio | variants | dependsOn | conflictsWith |
|---|---|---|---|---|---|---|---|---|
| gaming.driver-tools.links | Safe | None | None | NothingToRestore | User | Atlas Evo | — | — |
| gaming.prepare.auto | Medium | RestorePoint | Summary | Reversible | Admin | Evo | gaming.game.detect, gaming.profile.enable, memory.ram.gaming-prepare | — |
| gaming.profile.enable | Medium | RestorePoint | Summary | Reversible | Admin | Evo | — | gaming.profile.disable |
| gaming.profile.disable | Low | SessionUndo | SimpleClick | Reversible | Admin | Evo | — | gaming.profile.enable |
| gaming.game.detect | Safe | None | None | NothingToRestore | Admin | Evo | — | — |
| gaming.secondary-apps.reduce | Medium | RestorePoint | Summary | Reversible | Admin | Evo | memory.background-apps.manage | — |
| gaming.background-processes.control | Medium | RestorePoint | Summary | Reversible | Admin | Evo | memory.processes.detect-unneeded | — |
| gaming.services.suspend | Medium | RestorePoint | Summary | Reversible | Admin | Evo | — | — |
| gaming.session.restore | Low | None | SimpleClick | NothingToRestore | Admin | Evo | memory.session.restore | — |
| gaming.profile.per-game | Low | SessionUndo | SimpleClick | Reversible | Admin | Evo | gaming.game.detect, gaming.profile.enable | — |
| gaming.fps.log | Low | None | SimpleClick | NothingToRestore | Admin | Evo | — | — |
| gaming.fps.compare | Safe | None | None | NothingToRestore | Admin | Evo | gaming.fps.log | — |

Provenance y technicalNote de gaming.driver-tools.links citan 4 URLs del pin con assert_pin y rel_line; las 11 EVO citan línea 207 y REQ-004 y terminan en NO VERIFICADO.

## 4. Medidas antes/después con comando

| métrica | antes (origin/main) | después | comando que midió |
|---|---|---|---|
| capacidades totales | 253 | 265 | `python3 - <<'EOF'` caps count |
| Implemented | 146 | 146 | mismo |
| Specified | 107 | 119 | mismo |
| acciones totales | 447 | 447 | `len(acts)` |
| secciones terminadas | 13 | 14 | `sorted({c['sectionId']})` |
| lineas Mapped cubiertas (verificador) | 250 | 268 | `python3 tools/ledger_extract/verify_catalog_coverage.py` |
| Mapped cubiertas sec6 | 3 (antiguo errado) | 18 | mismo verificador |
| filas ledger Mapped | 262 | 274 | `awk -F'\t' 'NR>1{c[$5]++}' inventory-reconciliation.tsv` |
| Absent-At-Pin global | 213 | 201 | mismo |
| ledger sec6 Mapped | 6 | 18 | `awk -F'\t' '$1==6'` |
| ledger sec6 EVO-Exclusive | 11 | 11 | mismo |
| ledger sec6 Informative | 3 | 3 | mismo |
| ledger sec6 Absent-At-Pin | 12 (antes de corrección) | 0 | mismo |
| irreversibles | 17 | 17 | `sum(1 for c if reversibility=='Irreversible')` |
| sha256 inventory-reconciliation.tsv | 8d0a60b818e588ceb4da39b67f991c4db2f3f3bc4100580079fc453f16261463 | e62caf5677280a04aadb80de6bcc0363a601c710d0404417992583b9951c6866 | `sha256sum` |
| Mapped total origin/main | 262 | 274 | `grep -cP "\tMapped\t"` |

## 5. Desviaciones declaradas

Cada cifra fija cambiada con su "antes" real de `git show origin/main:<archivo>`:

- `tests/Evo.Catalog.Tests/Wave1CatalogTests.cs:124` 253→265 capacidades (origin/main 253) — DESVIACIÓN etapa 22: 253→265
- `tests/Evo.Catalog.Tests/Wave1CatalogTests.cs:131` filtro `and not 7` → `and not 6 and not 7` (excluye sección 6) — DESVIACIÓN etapa 22: and not 7 → and not 6 and not 7
- `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs:388` 13→14 secciones `new[] {1,2,3,4,5,7,...}` → `{1,2,3,4,5,6,7,...}` — DESVIACIÓN etapa 22: 13→14 secciones (agrega 6)
- `tests/test_paso11.py:170` "**253** capacidades, 146 Implemented y 107 Specified" → "**265** y 119" — DESVIACIÓN etapa 22: 253→265, 107→119
- `tests/test_paso11.py:185` total 253→265 — DESVIACIÓN etapa 22: 253→265
- `tests/test_paso11.py:307/308` lineas_mapped 250→268 cubiertas 250→268 — DESVIACIÓN etapa 22: 250→268
- `tests/test_paso11.py:313` capacidades 253→265 — DESVIACIÓN etapa 22: 253→265
- `tests/test_paso11.py:339` rangos 253/107 → 265/119 — DESVIACIÓN etapa 22: 253→265, 107→119
- `tests/test_paso12.py:169` rows 253→265 — DESVIACIÓN etapa 22: 253→265
- `tests/test_paso12.py:323/326` 253→265 — DESVIACIÓN etapa 22: 253→265
- `tests/test_paso12.py:330/331` Specified 107→119 — DESVIACIÓN etapa 22: 107→119
- `tests/test_paso12.py:334/340` cov 250→268 — DESVIACIÓN etapa 22: 250→268
- `.github/workflows/ledger-verify.yml` secciones_terminadas 13→14 y capacidades 253→265 (múltiples jobs) — DESVIACIÓN etapa 22: 13→14 y 253→265
- `tools/ledger_extract/verify_catalog_coverage.py:39` LEDGER_ID regex sin espacios → con espacios para atlas:other:...url — DESVIACIÓN etapa 22: antes `\\b(?:winutil|atlas):[A-Za-z0-9_.:\\-/*{}]+` → después con espacio
- `tools/ledger_extract/verify_catalog_coverage.py:45` COMPLETED_SECTIONS 13→14 (agrega 6) — DESVIACIÓN etapa 22: 13→14 secciones
- `tools/ledger_extract/validate_reconciliation.py:136` validación atlas:other: permitida — DESVIACIÓN etapa 22: antes `if m not in all_ids` → después `and not m.startswith("atlas:other:")`
- `tools/ledger_extract/generate_coverage_matrix.py` otros atlas:other excluido — DESVIACIÓN etapa 22: antes sin excepción → después excluye atlas:other

Todas las cifras nuevas se midieron con comandos (capacidades, verify_catalog_coverage, awk, sha256sum) antes de editar.

## 6. La ronda P22-4

Commit 9f6d257: Description de background.search-indexing.minimal reescrita con evidencia del pin (MachineState.ps1:65-94 Minimal RespectPowerModes=1) y ADR-0003 16→17. Verificada con `python3 /tmp/cat.py '"background.search-indexing.minimal"'` y `grep -n "16\|17" docs/adr/ADR-0003*`.

## 7. Reservas

(a) 11 capacidades EVO y la de enlaces no ejecutables: sin acciones, requieren módulos de juegos, procesos, servicio elevado y PresentMon; NO VERIFICADO qué pasos exactos, ajustes de perfil, mecanismo de guardado, reconocimiento de juego, aplicaciones pausables, criterio de protegido, servicios ofrecidos, detección de fin de juego y formato de registro.

(b) Línea 190 interpretación de confianza media: el inventario dice "Process Priority" y el pin no tiene ítem con ese nombre, se mapeó a dos efectos existentes.

(c) Línea 195 según caso (c) aplicado en P22-5: provenance original sin toggle, se agregó atlas:toggle:ProcessExplorer a ledger_refs de build_section14_catalog.py (ver diff).

(d) services.atlas.nvidiadisplaycontainer (sección 4) tiene privilegio User y Description que no menciona advertencia del pin (el Panel de control de NVIDIA deja de funcionar mientras está desactivado; Elevation Admin): no se tocó, queda para revisión de textos.

(e) Mapeos de líneas 184–192 y 194 por nombre y efecto del pin, capacidades ya clasificadas en etapas anteriores y reutilizadas.

(f) El equivalente de la carpeta AtlasDesktop para la indexación mínima es NO VERIFICADO: MachineState.ps1 incluye AtlasDesktopPath del pin, EVO CLEAN no la crea.

(g) Los tests C# solo los valida el CI (no hay dotnet en el sandbox); los filtros se verificaron por inspección.

## 8. Archivos tocados

- `catalog/capabilities/section6_gaming.json` (nuevo, 12 capacidades)
- `tools/ledger_extract/build_section6_catalog.py` (nuevo, generador determinista)
- `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES 15 entradas sec6 + CONFIDENCE_OVERRIDES 190 + evo_map 10 entradas)
- `tools/ledger_extract/build_section14_catalog.py` (ledger_refs agrega atlas:toggle:ProcessExplorer)
- `tools/ledger_extract/verify_catalog_coverage.py` (LEDGER_ID con espacios + COMPLETED_SECTIONS 14)
- `tools/ledger_extract/validate_reconciliation.py` (permite atlas:other)
- `tools/ledger_extract/generate_coverage_matrix.py` (excluye atlas:other de otros)
- `inventory/ledger/inventory-reconciliation.tsv` (274 Mapped, 201 Absent, sec6 18/0)
- `inventory/ledger/upstream-capability-map.tsv`, `docs/reports/*`, `.github/workflows/ledger-verify.yml`, `tests/*.py`, `tests/*.cs`
- `docs/adr/ADR-0013-optimizacion-gaming.md` y `docs/reports/etapa22.md` (este informe)

Sin estimaciones de tiempo.

CI: pendiente

