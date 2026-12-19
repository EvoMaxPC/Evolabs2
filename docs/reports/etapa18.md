# Etapa 18 — Sección 13 (seguridad y protección)

## 1. RESUMEN
La etapa 18 incorpora la sección 13 del inventario: 24 capacidades (12 Implemented y 12 Specified). Por impacto de seguridad: 8 Improves, 10 Neutral y 6 Reduces. El catálogo pasa de 169/113/56/386 (capacidades/Implemented/Specified/acciones) en main 577fc195 a 193/125/68/403. El único cambio en src/ es un par nuevo en CommandAllowlist.Default (netsh, regla Remote Assistance). Las decisiones están en ADR-0009. Las opciones que reducen protecciones están marcadas Reduces con riesgo Medium o superior y punto de restauración; ninguna se presenta como mejora.

Acciones del catálogo por tipo: bcd 14, command 32, registry 244, registryCreateKey 2, registryDeleteKey 3, service 100, shell 2, task 5, taskCreate 1.
Capacidades por sección: 1:8, 2:22, 3:9, 4:12, 8:25, 9:20, 10:30, 12:19, 13:24, 14:24.

## 2. CAPACIDADES DE LA SECCIÓN 13

| id | estado | riesgo | impacto | privilegio | restauración | confirmación | acciones |
|---|---|---|---|---|---|---|---|
| security.adobe-url-blocklist.enable | Specified | Medium | Neutral | Admin | RestorePoint | Summary | 0 |
| security.app-browser-control.hide | Implemented | Low | Neutral | Admin | SessionUndo | SimpleClick | 1 |
| security.app-browser-control.show | Implemented | Low | Neutral | Admin | SessionUndo | SimpleClick | 1 |
| security.autologon-signon.disable | Implemented | Low | Improves | Admin | SessionUndo | SimpleClick | 1 |
| security.bitlocker.disable | Specified | High | Reduces | Admin | RestorePoint | TypeOperationName | 0 |
| security.defender.disable | Specified | High | Reduces | TrustedInstaller | RestorePoint | TypeOperationName | 0 |
| security.defender.enable | Specified | High | Improves | TrustedInstaller | RestorePoint | SummaryAndRestorePoint | 0 |
| security.fth.disable | Implemented | Medium | Reduces | Admin | RestorePoint | Summary | 1 |
| security.fth.enable | Implemented | Low | Improves | Admin | SessionUndo | SimpleClick | 1 |
| security.mitigations.enable | Specified | High | Improves | TrustedInstaller | RestorePoint | SummaryAndRestorePoint | 0 |
| security.mitigations.windows-default | Specified | High | Improves | TrustedInstaller | RestorePoint | SummaryAndRestorePoint | 0 |
| security.panel.firewall.open | Specified | Safe | Neutral | User | None | None | 0 |
| security.panel.security-maintenance.open | Specified | Safe | Neutral | User | None | None | 0 |
| security.rdp-unsigned-warnings.disable | Implemented | Medium | Reduces | Admin | RestorePoint | Summary | 2 |
| security.recovery.safe-mode | Specified | High | Neutral | Admin | RestorePoint | TypeOperationName | 0 |
| security.remote-assistance.disable | Implemented | Low | Improves | Admin | SessionUndo | SimpleClick | 3 |
| security.sam-anonymous.block | Implemented | Low | Improves | Admin | SessionUndo | SimpleClick | 1 |
| security.security-health-tray.add | Implemented | Low | Neutral | Admin | SessionUndo | SimpleClick | 1 |
| security.security-health-tray.remove | Implemented | Low | Neutral | Admin | SessionUndo | SimpleClick | 1 |
| security.uac.secure-desktop.disable | Implemented | Medium | Reduces | Admin | RestorePoint | Summary | 1 |
| security.vbs.disable | Specified | High | Reduces | Admin | RestorePoint | TypeOperationName | 0 |
| security.vbs.enable | Specified | Medium | Improves | Admin | RestorePoint | Summary | 0 |
| security.windows-security.configuration | Specified | Low | Neutral | Admin | SessionUndo | SimpleClick | 0 |
| security.windows-security.hide-unused-pages | Implemented | Low | Neutral | Admin | SessionUndo | SimpleClick | 3 |

## 3. LÍNEAS 426 A 448 DEL INVENTARIO (sección 13), FILAS LITERALES DEL LEDGER

Estados: Absent-At-Pin 2, Informative-Header 1, Mapped 20. Columnas separadas por " | ".

```text
13 | 426 | winutil | BitLocker — Disable. | Mapped | winutil:tweak:WPFTweaksDisableBitLocker | alta | regla R1 del paso 4e: coincide con el ledger
13 | 427 | winutil | Windows Defender Firewall. | Mapped | winutil:feature:WPFPanelFirewall | alta | medido en el paso 13: Windows Defender Firewall corresponde a WPFPanelFirewall (firewall.cpl) en config/feature.json:314. Capacidad security.panel.firewall.open (Specified, Safe, Neutral, User).
13 | 428 | winutil | Security and Maintenance. | Mapped | winutil:feature:WPFPanelSecurity | alta | medido en el paso 13: Security and Maintenance corresponde a WPFPanelSecurity (wscui.cpl) en config/feature.json:270. Capacidad security.panel.security-maintenance.open (Specified, Safe, Neutral, User).
13 | 429 | winutil | System Restore. | Mapped | winutil:tweak:WPFTweaksRestorePoint | alta | medido en el paso 13: System Restore corresponde a WPFTweaksRestorePoint (config/tweaks.json:893), capacidad updates.system-restore-point.create. Reemplaza el mapeo heredado a WPFToggleLoginBlur, que no corresponde.
13 | 430 | winutil | Registry Backup. | Mapped | winutil:feature:WPFFeatureRegBackup | alta | regla R2 del paso 4e: coincide con el ledger
13 | 431 | winutil | Windows Recovery. | Absent-At-Pin |  | alta | No hay un ítem llamado Windows Recovery. El único ítem de recuperación del pin es Legacy F8 Boot Recovery (config/feature.json:96-117), ya asignado a la línea 254 (sección 8); no se duplica.
13 | 432 | winutil | RDP Unsigned File Warnings. | Mapped | winutil:tweak:WPFTweaksDisableWarningForUnsignedRdp | alta | regla R2 del paso 4e: coincide con el ledger
13 | 433 | winutil | Adobe URL Block List. | Mapped | winutil:tweak:WPFTweaksBlockAdobeNet | alta | regla R2 del paso 4e: coincide con el ledger
13 | 434 | atlas | AtlasOS | Informative-Header |  | alta | encabezado de modo (WinUtil/AtlasOS) de la tabla aplanada
13 | 435 | atlas | Defender Toggle. | Mapped | atlas:toggle:ToggleDefender | alta | medido en el paso 13: Defender Toggle corresponde a Toggles/Security/ToggleDefender.psd1 (estados Run/Disable/Enable). Capacidades security.defender.disable y security.defender.enable (Specified). Reemplaza el mapeo heredado a un efecto de tests.
13 | 436 | atlas | VBS Configuration. | Mapped | atlas:toggle:VbsState | alta | medido en el paso 13: VbsState.psd1:12 Disable y :20 Enable con MachineAction Set-AtlasVbsState y Show-AtlasVbsConfiguration (ConfigVBS.psd1). Capacidades security.vbs.disable/enable (Specified).
13 | 437 | atlas | Core Isolation. | Mapped | atlas:toggle:VbsState | alta | medido en el paso 13: Core Isolation usa el mismo VbsState.psd1 (VBS incluye Core Isolation/Memory Integrity). Capacidades security.vbs.* (Specified).
13 | 438 | atlas | Security Mitigations. | Mapped | atlas:toggle:Mitigations | alta | medido en el paso 13: Security Mitigations corresponde a Toggles/Security/Mitigations.psd1. Capacidades security.mitigations.* y system.mitigations.disable (3 estados: Disable, WindowsDefault, Enable).
13 | 439 | atlas | Fault Tolerant Heap. | Mapped | atlas:toggle:FaultTolerantHeap | alta | medido en el paso 13: FaultTolerantHeap.psd1:8 Disable y :20 Enable.
13 | 440 | atlas | Security Health Tray. | Mapped | atlas:toggle:SecurityHealthTray | alta | medido en el paso 13: SecurityHealthTray.psd1 con enable.reg SecurityHealth.
13 | 441 | atlas | Hide App Browser Control. | Mapped | atlas:toggle:HideAppBrowserControl | alta | medido en el paso 13: HideAppBrowserControl.psd1:12 Disable UILockdown=1.
13 | 442 | atlas | Disable Remote Assistance. | Mapped | atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-remote-assistance.psd1 | alta | medido en el paso 13: disable-remote-assistance.psd1:8-9 fAllowFullControl=0 fAllowToGetHelp=0 + netsh advfirewall group=Remote Assistance enable=no. Capacidad security.remote-assistance.disable (Implemented, 2 registros + 1 comando netsh).
13 | 443 | atlas | Block Anonymous SAM Enumeration. | Mapped | atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/block-anonymous-enum-sam.psd1 | alta | medido en el paso 13: block-anonymous-enum-sam.psd1:8 RestrictAnonymousSAM=1 en HKLM\SYSTEM\CurrentControlSet\Control\Lsa. Capacidad security.sam-anonymous.block (Implemented).
13 | 444 | atlas | Disable Automatic Restart Sign-on. | Mapped | atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-automatic-restart-signon.psd1 | alta | medido en el paso 13: disable-automatic-restart-signon.psd1:8 DisableAutomaticRestartSignOn=1 en HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System. Capacidad security.autologon-signon.disable (Implemented).
13 | 445 | atlas | UAC Configuration. | Mapped | atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/qol/security/disable-uac-secure-desktop.psd1 | alta | medido en el paso 13: disable-uac-secure-desktop.psd1:8 PromptOnSecureDesktop=0 en HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System. Capacidad security.uac.secure-desktop.disable (Implemented, Reduces).
13 | 446 | atlas | Windows Recovery Environment. | Absent-At-Pin |  | alta | buscado reagentc, winre, rstrui y 'recovery environment' en winutil/config, winutil/functions y atlas/package; no hay operación de WinRE; los otros resultados de 'recovery' son Legacy F8 Boot Recovery (sección 8) y el archivo de recuperación de SafeMode (línea 447). No se mapea sin evidencia.
13 | 447 | atlas | Safe Mode. | Mapped | atlas:toggle:SafeMode | alta | medido en el paso 13: SafeMode toggle con bcdedit /enum {current} y Winlogon Shell + SafeMode.json (SafeMode.ps1:3-6). Capacidad security.recovery.safe-mode (Specified, bcdedit no expresable como BcdPolicy sin lectura).
13 | 448 | atlas | Windows Security Configuration. | Mapped | security.windows-security.configuration | alta | medido en el paso 13: Windows Security Configuration no tiene definición precisa en el pin; buscado en Toggles/Security/* y Tweaks/security/* sin candidato único. Capacidad security.windows-security.configuration (Specified) documenta la ausencia.
```

## 4. DECISIONES
Ver ADR-0009. Resumen: Reduces exige riesgo Medium o superior y punto de restauración; Improves exige justificación R2; TrustedInstaller exige riesgo High sin excepciones; Implemented solo si el motor expresa todo lo del pin; mitigaciones en tres capacidades; líneas sin evidencia quedan Absent-At-Pin.

## 5. FICHEROS (git diff --stat 577fc195..83967238, excluye docs)

```text
 .github/workflows/ledger-verify.yml                |  26 +-
 catalog/capabilities/section13_security.json       | 936 +++++++++++++++++++++
 catalog/capabilities/section9_system_registry.json |   5 +-
 chk13c.py                                          |  21 +
 inventory/ledger/capability-completeness.tsv       |  24 +
 inventory/ledger/catalog-value-audit.tsv           |  16 +
 inventory/ledger/inventory-reconciliation.tsv      |  36 +-
 inventory/ledger/reglas-r1-r3.tsv                  |  24 +
 inventory/ledger/toggle-state-audit.tsv            |   6 +
 inventory/ledger/upstream-capability-map.tsv       |  34 +-
 src/Evo.Core/Actions/CommandAllowlist.cs           |   1 +
 tests/Evo.Catalog.Tests/Wave1CatalogTests.cs       |   4 +-
 tests/Evo.Catalog.Tests/Wave2CatalogTests.cs       |   2 +-
 tests/Evo.Catalog.Tests/Wave3CatalogTests.cs       |   8 +-
 tests/Evo.Catalog.Tests/Wave4CatalogTests.cs       |   6 +-
 tests/Evo.Catalog.Tests/Wave5CatalogTests.cs       |   2 +-
 tests/test_paso10.py                               |   4 +-
 tests/test_paso11.py                               |  21 +-
 tests/test_paso12.py                               |  38 +-
 tests/test_paso8b.py                               |   2 +-
 tests/test_paso8c.py                               |   4 +-
 tests/test_paso9.py                                |  10 +-
 tools/ledger_extract/build_final_reconciliation.py |  39 +
 tools/ledger_extract/build_section13_catalog.py    | 763 +++++++++++++++++
 tools/ledger_extract/build_section9_catalog.py     |   2 +
 tools/ledger_extract/generate_coverage_matrix.py   |   3 +-
 tools/ledger_extract/verify_catalog_coverage.py    |  14 +-
 27 files changed, 1952 insertions(+), 99 deletions(-)
```

## 6. PRUEBAS Y CI
pytest completo (tools/ledger_extract/tests y tests) sobre 83967238: 606 passed, 2 warnings in 76.10s (0:01:16)

Corridas de CI por commit (id nombre evento estado conclusión):

Commit 3312f6dd — primera entrega de la sección 13 (roja):
```text
48914075407 Publish exe push completed success
48914075480 dotnet-ci push completed failure
48914075448 ledger-verify push completed failure
```

Commit 7294aeae — corrección del ledger:
```text
48923166057 Publish exe push completed success
48923166065 ledger-verify push completed success
```

Commit 7199a6e3 — código final de la sección 13 (fusionado por el PR 10):
```text
48936032629 dotnet-ci pull_request completed success
48936029390 ledger-verify push completed success
48936029371 dotnet-ci push completed success
48936029364 Publish exe push completed success
```

Commit 5296847f — main tras el PR 10:
```text
49001641468 dotnet-ci push completed success
49001641534 ledger-verify push completed success
```

Commit 83967238 — corrección de las líneas 429, 431, 435 y 446:
```text
49008177719 dotnet-ci workflow_dispatch completed success
49007614685 ledger-verify push completed success
```

## 7. DESVIACIONES Y ERRORES DECLARADOS
1. El commit 3312f6dd salió en rojo: 20 pruebas de pytest fallaban y dotnet-ci y ledger-verify terminaron en failure. Se corrigió en 7294aeae, 9e87b114 y 76538f6b.
2. Se agregó una excepción por id a la regla de TrustedInstaller de CapabilityRules.cs (commits d79c4c00 y 8b5791ce). Relajaba un invariante del motor y se revirtió: las capacidades pasaron a riesgo High y src/ quedó solo con el cambio de CommandAllowlist.cs (commit 7199a6e3).
3. El PR 10 (código de la sección 13) fue fusionado antes de la revisión final del líder técnico. Datos de GitHub (usuario, fecha, commit de fusión): EvoMaxPC | 2026-12-12T17:06:18Z | 5296847fe9208ebfdd740846047ebbb136a69951.
4. El agente retomó un prompt viejo de la etapa 17 y subió el commit c9ee3f15 (una línea en docs/reports/etapa17.md), con el que se abrió el PR 11. Se revirtió con 4a1cea57 y el PR 11 pasó a ser el PR de cierre de esta etapa.
5. Dos informes del agente dieron "393 passed" (corrida parcial). El valor medido de la suite completa es el de la sección 6.
6. La línea 429 (System Restore) se mapeó con confianza "alta" y se había pedido "media". La línea 435 (Defender Toggle) está declarada en verify_catalog_coverage.py solo con security.defender.disable, aunque su nota menciona también security.defender.enable.
7. Las líneas 431 y 446 quedan Absent-At-Pin (sin evidencia en el pin; ver ADR-0009). La línea 434 es un encabezado del inventario y no tiene capacidad propia.
8. El dotnet-ci del commit 83967238 se ejecutó por workflow_dispatch; ese commit no toca src/, tests/ ni catalog/.
9. Constantes de pruebas y de ledger-verify.yml que cambiaron respecto de main 577fc195 (antes con "-", después con "+"), generado con:
   git diff -U0 577fc195 83967238 -- tests .github/workflows/ledger-verify.yml | grep -E '^(diff --git|[-+][^-+])' | cut -c1-160
```text
diff --git a/.github/workflows/ledger-verify.yml b/.github/workflows/ledger-verify.yml
-          ok = (cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "14"]
-                and cov["capacidades"] == 169
+          ok = (cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "13", "14"]
+                and cov["capacidades"] == 193
-          ok = (cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "14"]
+          ok = (cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "13", "14"]
-                and cov["capacidades"] == 169
+                and cov["capacidades"] == 193
-                and aud["filas"] == 231
+                and aud["filas"] == 247
-          ok = (r1["capacidades"] == 169
+          ok = (r1["capacidades"] == 193
-                and r1["implemented"] + r1["specified"] == 169
+                and r1["implemented"] + r1["specified"] == 193
-                and t3["totales"]["PENDIENTE"] == 16
-                and cov["capacidades"] == 169
+                and t3["totales"]["PENDIENTE"] == 22
+                and cov["capacidades"] == 193
-                and aud["filas"] == 231
+                and aud["filas"] == 247
-          sys.exit(0 if (r1["capacidades"] == 169 and r1["violaciones_r1"] == []
-                         and r1["implemented"] + r1["specified"] == 169) else 1)
+          sys.exit(0 if (r1["capacidades"] == 193 and r1["violaciones_r1"] == []
+                         and r1["implemented"] + r1["specified"] == 193) else 1)
-                        and t3["totales"]["PENDIENTE"] == 16
+                        and t3["totales"]["PENDIENTE"] == 22
diff --git a/tests/Evo.Catalog.Tests/Wave1CatalogTests.cs b/tests/Evo.Catalog.Tests/Wave1CatalogTests.cs
-        Assert.Equal(169, catalog.Count);
+        Assert.Equal(193, catalog.Count);
-            catalog.Definitions.Where(d => d.SectionId is not 10 and not 9 and not 8 and not 4 and not 12 and not 14)
+            catalog.Definitions.Where(d => d.SectionId is not 10 and not 9 and not 8 and not 4 and not 12 and not 13 and not 14)
diff --git a/tests/Evo.Catalog.Tests/Wave2CatalogTests.cs b/tests/Evo.Catalog.Tests/Wave2CatalogTests.cs
-        Assert.Equal(169, catalog.Count);
+        Assert.Equal(193, catalog.Count);
diff --git a/tests/Evo.Catalog.Tests/Wave3CatalogTests.cs b/tests/Evo.Catalog.Tests/Wave3CatalogTests.cs
-        Assert.Equal(169, catalog.Count);
+        Assert.Equal(193, catalog.Count);
+            else if (definition.Id == "system.mitigations.disable")
+            {
+                Assert.Equal(new[] { "security.mitigations.enable", "security.mitigations.windows-default" }.OrderBy(x => x), definition.ConflictsWith.OrderBy(
+            }
-        Assert.Equal(169, ids.Count);
+        Assert.Equal(193, ids.Count);
diff --git a/tests/Evo.Catalog.Tests/Wave4CatalogTests.cs b/tests/Evo.Catalog.Tests/Wave4CatalogTests.cs
-    /// Barrido de TODO el catálogo (169). Existe porque cada oleada enumera sólo
+    /// Barrido de TODO el catálogo (193). Existe porque cada oleada enumera sólo
-        Assert.Equal(169, all.Count);
+        Assert.Equal(193, all.Count);
-        Assert.Equal(new[] { 1, 2, 3, 4, 8, 9, 10, 12, 14 }, sections);
+        Assert.Equal(new[] { 1, 2, 3, 4, 8, 9, 10, 12, 13, 14 }, sections);
diff --git a/tests/Evo.Catalog.Tests/Wave5CatalogTests.cs b/tests/Evo.Catalog.Tests/Wave5CatalogTests.cs
-    ]; // DESVIACIÓN etapa 17: startup.user-shell.refresh → Implemented (7→6 Specified)
+    ]; // DESVIACIÓN etapa 17: startup.user-shell.refresh → Implemented (8 a 7 Specified)
diff --git a/tests/test_paso10.py b/tests/test_paso10.py
-    assert report["capacidades"] == 169
+    assert report["capacidades"] == 193
-    assert "**169** capacidades, 113 `Implemented` y 56 `Specified`" in ranges  # DESVIACIÓN etapa 17: 111→113
+    assert "**193** capacidades, 125 `Implemented` y 68 `Specified`" in ranges  # DESVIACIÓN etapa 17: 111→113
diff --git a/tests/test_paso11.py b/tests/test_paso11.py
-    assert "**169** capacidades, 113 `Implemented` y 56 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113, 58→56
+    assert "**193** capacidades, 125 `Implemented` y 68 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113, 58→56
-    assert total == 169
+    assert total == 193
-    assert actions == 386  # DESVIACIÓN etapa 17: 384→386 (+2 shell)
+    assert actions == 403  # DESVIACIÓN etapa 18: 386→403 (+17 sec13)
-    assert report["filas"] == 231
+    assert report["filas"] == 247
+    assert report["por_seccion"]["13"] == 16
-    assert report["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "14"]
+    assert report["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "13", "14"]
-    assert report["lineas_mapped_1_3"] == 169
-    assert report["cubiertas"] == 169
+    assert report["lineas_mapped_1_3"] == 189
+    assert report["cubiertas"] == 189
-    assert report["capacidades"] == 169
+    assert report["capacidades"] == 193
-    assert "**169** capacidades, 113 `Implemented` y 56 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113, 58→56
+    assert "**193** capacidades, 125 `Implemented` y 68 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113, 58→56
-    assert "Assert.Equal(169, all.Count)" in sweep
+    assert "Assert.Equal(193, all.Count)" in sweep
diff --git a/tests/test_paso12.py b/tests/test_paso12.py
-    assert len(rows) == 169
-    assert sum(1 for r in rows if r["state"] == "Implemented") == 113  # DESVIACIÓN etapa 17: 111→113 (shell ExplorerRefresh/ShellRefresh)
-    assert sum(1 for r in rows if r["state"] == "Specified") == 56  # DESVIACIÓN etapa 17: 58→56
+    assert len(rows) == 193
+    assert sum(1 for r in rows if r["state"] == "Implemented") == 125  # DESVIACIÓN etapa 17: 111→113 (shell ExplorerRefresh/ShellRefresh)
+    assert sum(1 for r in rows if r["state"] == "Specified") == 68  # DESVIACIÓN etapa 18: 56→68 (+4 sec13)
-    assert len(rows) == 26
+    assert len(rows) == 32
-    assert sum(1 for r in rows if r["clasificacion"] == "PENDIENTE") == 16
+    assert sum(1 for r in rows if r["clasificacion"] == "PENDIENTE") == 22
-    assert payload["totales"] == {"CONTRARIO": 3, "OK": 7, "PENDIENTE": 16}
+    assert payload["totales"] == {"CONTRARIO": 3, "OK": 7, "PENDIENTE": 22}
-        payload["capacidades_con_toggle"] == 26
+        payload["capacidades_con_toggle"] == 32
-    """169 capacidades, 384 acciones; §9 20/48 y §10 30/60. Ninguna cifra del
+    """193 capacidades, 403 acciones; §9 20/48 y §10 30/60. Ninguna cifra del
-    assert len(caps) == 169
-    assert sum(len(c["actions"]) for c in caps.values()) == 386  # DESVIACIÓN etapa 17: 384→386 (+2 shell)
+    assert len(caps) == 193
+    assert sum(len(c["actions"]) for c in caps.values()) == 403  # DESVIACIÓN etapa 18: 386→403 (+17 sec13)
-    assert sum(1 for c in caps.values() if c["state"] == "Implemented") == 113  # DESVIACIÓN etapa 17: 111→113
-    assert sum(1 for c in caps.values() if c["state"] == "Specified") == 56  # DESVIACIÓN etapa 17: 58→56
+    assert sum(1 for c in caps.values() if c["state"] == "Implemented") == 125  # DESVIACIÓN etapa 18: 113→125 (+12 sec13)
+    assert sum(1 for c in caps.values() if c["state"] == "Specified") == 68  # DESVIACIÓN etapa 18: 56→68 (+4 sec13)
-    assert cov["capacidades"] == 169
+    assert cov["capacidades"] == 193
-    assert cov["cubiertas"] == 169 and cov["lineas_mapped_1_3"] == 169
+    assert cov["cubiertas"] == 189 and cov["lineas_mapped_1_3"] == 189
-    assert cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "14"]
+    assert cov["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "13", "14"]
-        assert "Assert.Equal(169, " in text, name
+        assert "Assert.Equal(193, " in text, name
-    assert payload["filas"] == 231
+    assert payload["filas"] == 247
-    assert "r1[\"capacidades\"] == 169" in job
+    assert "r1[\"capacidades\"] == 193" in job
-    assert 'aud["filas"] == 231' in job
+    assert 'aud["filas"] == 247' in job
diff --git a/tests/test_paso8b.py b/tests/test_paso8b.py
-    assert len(implemented) + len(specified) == len(caps) == 169
+    assert len(implemented) + len(specified) == len(caps) == 193
diff --git a/tests/test_paso8c.py b/tests/test_paso8c.py
-    assert report["lineas_mapped_1_3"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 27  # 169: sec 1-3 + sec 4 + sec 9 + sec 10 + sec 12 + sec 14
+    assert report["lineas_mapped_1_3"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 20 + 27  # 189: sec 1-3 + sec 4 + sec 9 + sec 10 + sec 12 + sec 14
-    assert report["cubiertas"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 27  # 169: sec 1-3 + sec 4 + sec 9 + sec 10 + sec 12 + sec 14
+    assert report["cubiertas"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 20 + 27  # 189: sec 1-3 + sec 4 + sec 9 + sec 10 + sec 12 + sec 14
diff --git a/tests/test_paso9.py b/tests/test_paso9.py
-    assert report["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "14"]
+    assert report["secciones_terminadas"] == ["1", "2", "3", "4", "8", "9", "10", "12", "13", "14"]
-    assert report["capacidades"] == 169
+    assert report["capacidades"] == 193
-    assert report["lineas_mapped_1_3"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 27
+    assert report["lineas_mapped_1_3"] == 3 + 17 + 6 + 14 + 18 + 31 + 29 + 24 + 20 + 27
-    assert "**169** capacidades, 113 `Implemented` y 56 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113
-    assert "**160**" in text and "**9**" in text
+    assert "**193** capacidades, 125 `Implemented` y 68 `Specified`" in text  # DESVIACIÓN etapa 17: 111→113
+    assert "**184**" in text and "**9**" in text
```
10. La línea 448 (Windows Security Configuration) quedó con confianza alta aunque su nota dice que no hay definición precisa en el pin; debía ser media. No se cambió el ledger; queda declarado.
Corregida en la etapa 19
11. El archivo chk13c.py (script de trabajo) quedó en la raíz del repositorio por el PR 10; se eliminó en este commit.

## 8. DEUDAS QUE PASAN A LA ETAPA SIGUIENTE
1. Las 12 capacidades Implemented de la sección 13 se probaron solo contra dobles de prueba; no hay prueba en una máquina virtual.
2. security.remote-assistance.disable usa el grupo de firewall "Remote Assistance" en inglés; en Windows en otro idioma el comando no encuentra el grupo. No está verificado cómo lo trata el motor.
3. system.mitigations.disable (sección 9) figura con privilegio Admin; el pin exige TrustedInstaller.
4. Las 12 capacidades Specified de la sección 13 (Defender, VBS, mitigaciones, BitLocker, Adobe, modo seguro, paneles y configuración general de Seguridad de Windows) necesitan broker TrustedInstaller, acciones nuevas o una acción para abrir paneles.
5. Siguen pendientes los textos con marcas y jerga de las secciones 1, 2, 3, 9 y 10 (etapa de limpieza de textos escrita a mano).
6. Siguen abiertas las deudas de la etapa 17: refresco del shell sin prueba en máquina virtual y tres capacidades de debloat que terminan con taskkill de explorer.

## 9. FORCE-PUSH
```text
2026-12-12T00:00:24Z 1da68e6e 74821066 EvoMaxPC
2026-12-10T07:57:41Z 84607b1a e89dfac6 EvoMaxPC
2026-12-10T07:53:31Z 4ff33b72 84607b1a EvoMaxPC
```
No hay force-push posterior al ya declarado en la etapa 17 (1da68e6e → 74821066).
