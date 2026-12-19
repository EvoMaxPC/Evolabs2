# Etapa 19 — Sección 11 (Red y Conectividad)

Generado: 2026-12-12 · Rama: `arena/5e6b0783-evo-optimizer-on` · Pins fijados en `inventory/upstream.lock.json`

## 1. Alcance y fuentes

**Alcance:** catálogo, ledger y documentación de la sección 11 (RED Y CONECTIVIDAD) del inventario aplanado (26 líneas, 369 a 394: 2 encabezados informativos, 20 Mapped y 4 Absent-At-Pin).

**Fuentes fijadas (no se copia código, solo literales):**
- **WinUtil** `70c23c80641d7370532af2f619b2842658600842` (ChrisTitusTech/winutil, commit 2026-11-18) — `config/tweaks.json`, `config/feature.json`, `config/dns.json`, `functions/private/Set-WinUtilDNS.ps1`, `functions/private/Invoke-WinUtilSSHServer.ps1`
- **Atlas** `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f` (Atlas-OS/Atlas, commit 2026-11-23) — `package/Executables/AtlasModules/Scripts/Tweaks/networking/*.psd1`, `Toggles/General/FileSharing.psd1`, `Scripts/Modules/Atlas.Network/Domain/*.ps1`

**Generadores:** `tools/ledger_extract/build_section11_catalog.py` (determinista, orden por id, LF, UTF-8, 3 espacios) → `catalog/capabilities/section11_network.json` (11 capacidades). `build_final_reconciliation.py` corrige ledger vía `MAPPED_OVERRIDES` y `ABSENT_OVERRIDES`. `build_section14_catalog.py` añade `ledger_ref` de red.

**ADR:** `docs/adr/ADR-0010-red-y-conectividad.md` (Aceptado) — decisiones R1 (6 Specified por motor sin netsh/bindings), R2 (3 Improves justificadas), regla de Reduces (ADR-0003): Riesgo alto, punto de restauración (ssh High/SummaryAndRestorePoint).

**Sin cambios en `src/` ni en `CommandAllowlist`.**

## 2. Capacidades nuevas (11)

| id | estado | riesgo | privilegio | impacto seguridad | acciones | origen pin |
|---|---|---|---|---|---|---|
| `network.dns.servers` | Specified | Low | Admin | Neutral | — (descubre adaptadores, Set-DnsClientServerAddress + DoH, R1) | `WPFchangedns` + `Set-WinUtilDNS.ps1` + `dns.json` |
| `network.file-sharing` | Specified | Medium | Admin | Neutral | — (bindings ms_msclient/ms_server, NetBT, firewall, R1) | `Toggles/General/FileSharing.psd1` |
| `network.ipv6.disable` | Specified | Medium | Admin | Neutral | — (DisabledComponents=255 + Disable-NetAdapterBinding, R1) | `WPFTweaksDisableIPv6` |
| `network.ipv6.prefer-ipv4` | Implemented | Low | Admin | Neutral | `registry` DisabledComponents=32 | `WPFTweaksIPv46` |
| `network.llmnr.disable` | Implemented | Low | Admin | Improves | `registry` EnableMulticast=0 | `disable-llmnr.psd1` |
| `network.panel.connections` | Specified | Safe | User | Neutral | — (ncpa.cpl) | `WPFPanelNetwork` |
| `network.smb.anonymous-access.restrict` | Implemented | Low | Admin | Improves | `registry` RestrictNullSessAccess=1 | `restrict-anonymous-access.psd1` |
| `network.smb.anonymous-enumeration.restrict` | Implemented | Low | Admin | Improves | `registry` RestrictAnonymous=1 | `restrict-anonymous-enumeration.psd1` (STIG V-220930) |
| `network.smb.bandwidth-throttling.disable` | Implemented | Low | Admin | Neutral | `registry` DisableBandwidthThrottling=1 | `disable-smb-bandwidth-throttling.psd1` |
| `network.ssh-server.enable` | Specified | High | Admin | Reduces | — (OpenSSH.Server + firewall TCP22, R1) | `WPFWinUtilSSHServer` |
| `network.teredo.disable` | Specified | Low | Admin | Neutral | — (DisabledComponents=1 + netsh teredo, R1) | `WPFTweaksTeredo` |

**Totales catálogo tras etapa 19 (medidos PASO 1, corregido variant):** 204 capacidades (130 Implemented, 74 Specified), 408 acciones (registry 249, service 100, command 32, bcd 14, task 5, taskCreate 1, registryDeleteKey 3, registryCreateKey 2, shell 2, bcd 14), con variants no vacío 204.

## 3. Inventario líneas 369–394 — decisión final

| línea | texto | status final | mapped_ids / capacidad |
|---|---|---|---|
| 369 | WinUtil | Informative-Header | — (encabezado de modo) |
| 370 | DNS Configuration. | Mapped | `network.dns.servers` (Specified, R1) |
| 371 | DNS Benchmark. | Mapped | `repair.dns-benchmark` (reuso §14) |
| 372 | IPv6 — Prefer IPv4. | Mapped | `network.ipv6.prefer-ipv4` (Implemented) |
| 373 | IPv6 — Disable. | Mapped | `network.ipv6.disable` (Specified, R1, conflicts 372/374) |
| 374 | Teredo — Disable. | Mapped | `network.teredo.disable` (Specified, R1, conflicts 372/373) |
| 375 | Network Reset. | Mapped | `repair.network-configuration-reset` (reuso §14, WPFFixesNetwork) |
| 376 | NTP Server Configuration. | Mapped | `repair.ntp-fix` (reuso §14, WPFFixesNTPPool) |
| 377 | Winget Network Fixes. | Mapped | `repair.winget-reinstall` (reuso §14) |
| 378 | Network Troubleshooting. | Absent-At-Pin | — (sin ítem, ver §4) |
| 379 | Network Connections Panel. | Mapped | `network.panel.connections` (Specified, Safe/User) |
| 380 | OpenSSH Server. | Mapped | `network.ssh-server.enable` (Specified, High/Reduces, R1) |
| 381 | AtlasOS | Informative-Header | — (encabezado de modo) |
| 382 | Atlas Network Settings. | Mapped | `repair.network-adapter-defaults` (reuso §14, DefaultAtlasNetwork) |
| 383 | Disable LLMNR. | Mapped | `network.llmnr.disable` (Implemented, Improves) |
| 384 | Disable SMB Bandwidth Throttling. | Mapped | `network.smb.bandwidth-throttling.disable` (Implemented) |
| 385 | Restrict Anonymous Access. | Mapped | `network.smb.anonymous-access.restrict` (Implemented, Improves) |
| 386 | Restrict Anonymous Enumeration. | Mapped | `network.smb.anonymous-enumeration.restrict` (Implemented, Improves) |
| 387 | File Sharing Configuration. | Mapped | `network.file-sharing` (Specified, R1, Medium/RestorePoint) |
| 388 | Network Discovery. | Mapped | `services.atlas.networkdiscovery` (reuso §4) |
| 389 | Lanman Workstation. | Mapped | `services.atlas.lanmanworkstation` (reuso §4) |
| 390 | Default Atlas Network. | Mapped | `repair.network-adapter-defaults` (reuso §14, modo Atlas) |
| 391 | Windows Default Network. | Mapped | `repair.network-adapter-defaults` (reuso §14, modo Windows inverso) |
| 392 | Update Network Drivers. | Absent-At-Pin | — (genérico, ver §4) |
| 393 | DNS and Network Configuration. | Absent-At-Pin | — (individualizados, ver §4) |
| 394 | Mobile Hotspot Compatibility. | Absent-At-Pin | — (sin ítem, ver §4) |

**Balance sección 11:** 26 filas → 20 Mapped, 4 Absent-At-Pin, 2 Informative-Header. Ledger global tras etapa 19: 588 filas, Mapped 235, Absent-At-Pin 240, Informative-Header 71, EVO-Exclusive 37, Mapped-To-App 5.

## 4. Búsquedas registradas y ausencias

Todas las ausencias se declaran en `ABSENT_OVERRIDES` con motivo medido y comando de búsqueda.

| línea | ausencia | búsqueda ejecutada | resultado |
|---|---|---|---|
| 378 | Network Troubleshooting | `grep -rn "Troubleshoot" winutil/config winutil/functions  + grep "WPFFixesNetwork|WPFFixesWinget|WPFFixesNTPPool|WPFPanelNetwork|WPFWinUtilSSHServer" inventory/ledger/*` | Sin ítem Troubleshoot; los ítems de red del pin son Reset (WPFFixesNetwork), WinGet (WPFFixesWinget), NTP (WPFFixesNTPPool), panel (WPFPanelNetwork) y SSH (WPFWinUtilSSHServer). |
| 392 | Update Network Drivers | `grep -rn "UpdateDrivers|Update-Drivers" atlas/package/Toggles atlas/Scripts --include="*.psd1" --include="*.ps1"` | Único ítem drivers es toggle genérico `Toggles/General/UpdateDrivers.psd1` + `Scripts/Operations/Update-Drivers.ps1`, no específico de red. |
| 393 | DNS and Network Configuration | `grep -rn "network.dns\|network.smb\|network.llmnr\|FileSharing\|NetworkDiscovery\|Lanman" catalog/capabilities/section11*` | Sin ítem con ese nombre; ajustes individualizados en líneas 382–391 (LLMNR, SMB, FileSharing, Discovery, Lanman, adaptadores). |
| 394 | Mobile Hotspot Compatibility | `grep -rn "hotspot\|tethering\|icssvc\|MobileHotspot" atlas/package --include="*.psd1" --include="*.ps1"` (y en winutil) | 0 coincidencias en todo AtlasModules. |

Comandos reproducibles: los mismos que en `tools/ledger_extract/build_final_reconciliation.py` (grep sobre pins en `/tmp/upstream`).

## 5. Desviaciones — cifras fijas actualizadas

Toda cifra es **medida** por scripts, no inventada. Tabla antes→después:

| fichero / constante | antes | después | motivo |
|---|---|---|---|
| `catalog/capabilities/*.json` total capacidades | 193 | **204** (+11 §11) | `caps+=json.load(...)` PASO 1 |
| `state` Implemented | 125 | **130** (+5 Implemented §11) | `Counter(c["state"])` |
| `state` Specified | 68 | **74** (+6 Specified §11) | `Counter(c["state"])` |
| acciones totales (todos los tipos) | 403 | **408** (+5 registry §11) | `sum(acc.values())` |
| `audit_catalog_values` filas | 247 | **252** (+5 registry) | `audit_catalog_values.py --json` |
| `verify_catalog_coverage` capacidades | 193 | **204** | `verify_catalog_coverage.py --json` |
| con variants no vacío | 193 | **204** | fix Variant enum |
| `verify_catalog_coverage` lineas_mapped_1_3 | 189 (3+17+6+14+18+31+29+24+20+27) | **209** (+20 §11) | `cov["lineas_mapped_1_3"]` |
| `verify_catalog_coverage` cubiertas | 189 | **209** | `cov["cubiertas"]` |
| `verify_catalog_coverage` secciones_terminadas | `[1,2,3,4,8,9,10,12,13,14]` | **`[1,2,3,4,8,9,10,11,12,13,14]`** | +§11 |
| `Wave*.cs` `Assert.Equal(193` | 193 | **204** | mismo catálogo |
| `Wave*.cs` `Assert.Equal(125` / `68` | 125/68 | **130/74** | mismo |
| `rangos-build.md` full builds | 184 | **195** | `195 con builds completas, 9 recortadas` |
| `plan-oleadas.md` / `rangos-build.md` repro | old sha | **67323e74...** | `build_wave_plan.py`, `build_build_ranges_report.py` |
| `inventory-reconciliation.tsv` sha | d08a3301... | **67323e74...** | confianza 448 alta→media |
| `.github/workflows/ledger-verify.yml` `cov["capacidades"]==193` | 193 | **204** | 4 jobs |
| `.github/workflows/ledger-verify.yml` `aud["filas"]==247` | 247 | **252** | 2 jobs |
| `.github/workflows/ledger-verify.yml` `r1["capacidades"]==193` | 193 | **204** | 2 jobs |

**No se relajó ningún invariante:** solo se actualizaron conteos; lógica de tests y workflow intacta (R1/R2/R3, reversibilidad, determinismo).

## 6. Deudas declaradas

| deuda | detalle | seguimiento |
|---|---|---|
| **Teredo e IPv6 completo quedan Specified** | El motor no revierte `netsh interface teredo set state ...` ni `Disable-NetAdapterBinding/Enable-NetAdapterBinding` por adaptador; ambas capacidades quedan Specified con motivo R1 en provenance/description. | ADR-0010, `network.teredo.disable`, `network.ipv6.disable` |
| **Capacidades Implemented se prueban con fakes** | Las 5 registry puras (§11) se validan con `registry` executor fake (valor 32/0/1) y no contra Windows real; `FakeRegistry` en tests. | `tests/test_paso*` |
| **Toggle genérico de drivers queda pendiente** | `atlas:toggle:UpdateDrivers` (AtlasOS genérico) no es específico de red; línea 392 queda Absent-At-Pin con justificación. Permanece `pending` en `inventory/ledger/upstream-capability-map.tsv` (279 pending totales tras etapa 19). | `upstream-capability-map.tsv` `pending` 279 |
| **Network Reset / LLMNR no tienen rollback de red real** | `repair.network-adapter-defaults` restablece pilas/dispositivos vía `Set-AtlasNetworkDefaultState`; el estado previo no se guarda (RestorePoint). | `section14_repair_diagnostic.json` |
| **SSH amplía superficie** | `network.ssh-server.enable` instala OpenSSH.Server y abre TCP22; riesgo High, Reduces, RestorePoint, requiere CommandAllowlist (fuera de alcance etapa 19). | ADR-0010, regla de Reduces (ADR-0003): Riesgo alto, punto de restauración |
| **Tests de historial fallan localmente** | En el sandbox del agente fallaron 4 tests de historial de git (`test_ntp_servers_estado_por_commit` y los 3 de `test_reproducibilidad_worktrees`) y pasan en la CI, causa no investigada. | `tools/ledger_extract/tests/test_report_specified_history.py`, `tools/ledger_extract/tests/test_reproducibilidad_worktrees.py` |
| **Implementadas §11 solo con fakes** | Las capacidades Implemented de la sección 11 solo se probaron con fakes. | `FakeRegistry`, `tests/test_paso*` |

## 7. Verificaciones ejecutadas

| comando | resultado |
|---|---|
| `python3 tools/ledger_extract/build_section11_catalog.py --check` | `section11_network.json reproducible: OK (11 capacidades)` |
| `python3 tools/ledger_extract/build_section14_catalog.py --check` | `section14_repair_diagnostic.json reproducible: OK (24 capacidades)` |
| `python3 tools/ledger_extract/build_final_reconciliation.py --check` | `reconciliación e informe reproducibles: OK` (sha `67323e74...`, 588 filas) |
| `python3 tools/ledger_extract/verify_catalog_coverage.py` | `capacidades 204, lineas Mapped 209, cubiertas 209, huecos 0, sección 11: 20 Mapped 20 cubiertas — veredicto OK` |
| `python3 tools/ledger_extract/audit_catalog_values.py` | `filas 252, sin_excepcion 0` (tras regenerar `catalog-value-audit.tsv`; 8 preexistentes corregidas con upstream fetch) |
| `python3 tools/ledger_extract/report_rules_state.py` | `204 caps, Implemented 130 Specified 74, Improves 19, R3 aplica 18 R3_ok 18` |
| `python3 tools/ledger_extract/build_wave_plan.py --check` | `plan-oleadas.md reproducible: OK` |
| `python3 tools/ledger_extract/build_build_ranges_report.py --check` | `rangos-build.md reproducible: OK` (204 caps, 195 con builds completas, 9 recortadas) |
| `python3 tools/ledger_extract/measure_capability_completeness.py --check` | `204 caps, 130 Implemented, 74 Specified, violaciones R1 0` |
| `python3 tools/ledger_extract/measure_toggle_states.py --check` | `32 toggles, OK 7 PENDIENTE 22 CONTRARIO 3` |
| `python3 tools/ledger_extract/generate_coverage_matrix.py --check` | `matriz reproducible: OK` (sha `67323e74...`) |
| `python3 -m pytest -q` | **606 passed** (0 failed) tras actualizar cifras fijas — sin cambios de lógica |

**CI:** `ledger-verify` corre los mismos checks con `fetch_upstream --dest /tmp/upstream` (pins 70c23c8/ec3c405) y compara TSV/MD versionados.

**Evidencia CI head 59fe91d:** ledger-verify run 49070501514 con 606 passed; dotnet-ci push run 49070501521 y pull_request run 49070504490, ambos con 583 de 583 en windows-2025 y windows-11-arm; Publish exe run 49070501509 en success.

---
*Informe de la etapa 19 — sección 11 (red y conectividad). Sin cambios en `src/` ni `CommandAllowlist`. Cifras actualizadas con desviación antes→después.*
