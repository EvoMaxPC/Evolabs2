#!/usr/bin/env python3
"""Etapa 12 (ADR-0005): comandos de la seccion 14, conflicto simetrico de las dos
capacidades de hora y notas tecnicas sin la espera de ADR-0005.
Determinista y sin red. Uso: python tools/ledger_extract/apply_stage12_command_capabilities.py [--check]"""
import copy
import glob
import itertools
import json
import re
import sys

NTP_IMPLEMENTED = True
NTP_REASON = ""

def reemplazar_frase(nota, reemplazo):
    clave = "ADR-0005, pendiente"
    i = nota.find(clave)
    if i < 0:
        return nota + " " + reemplazo
    k = nota.rfind(". ", 0, i)
    s = 0 if k < 0 else k + 2
    e = nota.find(". ", i)
    fin = len(nota) if e < 0 else e + 1
    return nota[:s] + reemplazo + nota[fin:]

PHRASE = re.compile(r"[Rr]equiere acci[oó]n de comando del motor \(ADR-0005, pendiente\)\.?")


def cmd(order, description, file_name, arguments, timeout):
    return {"type": "command", "order": order, "description": description,
            "fileName": file_name, "arguments": list(arguments),
            "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": timeout}


def svc(order, description, operation):
    return {"type": "service", "order": order, "description": description,
            "serviceName": "w32time", "operation": operation}


NET_NOTE = ("Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta netsh winsock reset y "
            "netsh int ip reset, y la línea 4 pide reiniciar el equipo. Implementado en la etapa 12 con dos "
            "acciones de comando (ADR-0005): netsh.exe winsock reset y netsh.exe int ip reset, con el código "
            "de salida 0 como único éxito. El pin no comprueba códigos de salida; NO VERIFICADO en este "
            "entorno qué códigos devuelve netsh int ip reset en cada compilación porque no hay Windows. "
            "El estado anterior es legible con netsh int ip show config, netsh winsock show catalog y "
            "netsh dump, pero el motor no lo captura: el diario anota los comandos como no restaurables y "
            "la vuelta atrás es el punto de restauración del sistema (NO VERIFICADO que reponga Winsock y "
            "TCP/IP). Se clasifica Reversible con RestorePoint; Risk High y Confirmation SummaryAndRestorePoint.")

STORE_DESC = "Vuelve a registrar los componentes de la tienda de Microsoft y actualiza en segundo plano su aplicación de compras, sin abrir la tienda."
STORE_NOTE = ("Línea 471 inventario sección 14: Fix Microsoft Store Issues. El pin ejecuta WSReset.exe -i "
              "desde System32 con espera de 5 minutos (Update-Windows.ps1:1593-1601). El comentario de las "
              "líneas 1588-1592 dice que el modificador no está documentado, que se ejecuta sin ventana, que "
              "vuelve a registrar los marcos de la tienda y actualiza en segundo plano la aplicación de "
              "compras, y que wsreset sin parámetros abre la tienda y no se usa. Después el pin espera la "
              "cola de instalación de la tienda y registra un inventario (líneas 1602-1605); eso es "
              "seguimiento del resultado y no se reproduce. Implementado en la etapa 12 con una acción de "
              "comando (ADR-0005): wsreset.exe -i, tiempo máximo 300 segundos y código de salida 0 como "
              "único éxito, igual que el pin (línea 1605). No cambia estado persistente que el motor pueda "
              "devolver: NothingToRestore.")

NTP_NOTE_OK = ("Línea 458 inventario sección 14: NTP Fix. El pin (Invoke-WPFFixesNTPPool.ps1:11-15) inicia "
               "w32time, ejecuta w32tm /config /update con manualpeerlist pool.ntp.org,0x8 y syncfromflags "
               "MANUAL, reinicia w32time y ejecuta w32tm /resync. Implementado en la etapa 12 con cinco "
               "acciones en este orden: iniciar el servicio w32time, comando w32tm.exe /config /update "
               "/manualpeerlist:pool.ntp.org,0x8 /syncfromflags:MANUAL, detener el servicio, iniciarlo de "
               "nuevo y comando w32tm.exe /resync. El reinicio del servicio se expresa como parada más "
               "arranque porque el motor no tiene una acción de reinicio. Los comandos w32tm no tienen "
               "inversa en el motor (el diario los anota como no restaurables); el estado de ejecución del "
               "servicio sí se devuelve. La vuelta atrás de la configuración horaria es el punto de "
               "restauración (NO VERIFICADO que reponga NtpServer). NO VERIFICADO en este entorno qué código "
               "devuelve w32tm /resync sin red porque no hay Windows. Esta capacidad y "
               "system.time.ntp-servers escriben el mismo valor NtpServer con servidores distintos, por eso "
               "se declaran en conflicto. Se clasifica Reversible con RestorePoint; Risk High y "
               "Confirmation SummaryAndRestorePoint.")

EXPLORER_NOTE = ("Línea 470 inventario sección 14: Fix Explorer Runtime Error. El pin ejecuta taskkill.exe /F "
                 "/IM explorer.exe y después Start-Process explorer.exe (Invoke-WinUtilExplorerUpdate.ps1:"
                 "37-38). NO EXPRESABLE: el ejecutor de comandos de EVO solo resuelve programas de la carpeta "
                 "System32 (ProcessCommandRunner.cs:94-106) y espera a que el proceso termine (línea 76), y "
                 "explorer.exe está en la carpeta de Windows y el pin lo lanza sin esperar su salida; con la "
                 "lista permitida solo se podría expresar la primera mitad del pin (cerrar el Explorador), y "
                 "R1 no permite marcar Implemented una capacidad que expresa solo una parte. No cambia estado "
                 "persistente: NothingToRestore. Requiere ampliar el ejecutor en una etapa del motor.")

SAFE_NOTE = ("Línea 473 inventario sección 14: Safe Mode. El toggle (Toggles/Troubleshooting/SafeMode.ps1:5-10 "
             "y SafeMode.psd1:9-33) ofrece cuatro estados (Minimal, CommandPrompt, Networking y Exit) y "
             "Scripts/Operations/SafeMode.ps1 cambia los valores de arranque con bcdedit. NO EXPRESABLE: ese "
             "script no ejecuta solo comandos fijos: lee la configuración actual con bcdedit /enum {current} "
             "(líneas 51-73), define funciones que leen y escriben el valor Shell de Winlogon (líneas 75 y "
             "siguientes) y define un SafeMode.json en una carpeta de recuperación (línea 34); el motor no "
             "tiene una acción que lea un valor, lo guarde y lo reponga. NO VERIFICADO: los comandos exactos "
             "de bcdedit (líneas 90-188) no se han transcrito aquí. Se mantiene Reversible con RestorePoint, "
             "Risk Medium y Confirmation Summary; el estado Exit es el inverso explícito del pin "
             "(SafeMode.psd1:28-33).")

REPORT_TEXT = "No es un comando: es una función de lectura o de informe del pin que requiere un módulo propio de EVO en una etapa futura; el motor todavía no la ejecuta."
COMPLEX_TEXT = "Sigue Specified (R1): todavía no expresa todo lo que hace el pin con las acciones actuales del motor; no depende de ADR-0005, que ya cubre los comandos."
EXPLORER_TEXT = """NO EXPRESABLE: el ejecutor de comandos de EVO solo resuelve programas de la carpeta System32 (ProcessCommandRunner.cs:94-106) y espera a que el proceso termine (línea 76), y explorer.exe está en la carpeta de Windows y el pin lo lanza sin esperar su salida; con la lista permitida solo se podría expresar la primera mitad del pin (cerrar el Explorador), y R1 no permite marcar Implemented una capacidad que expresa solo una parte. No cambia estado persistente: NothingToRestore. Requiere ampliar el ejecutor en una etapa del motor."""
SAFE_TEXT = """NO EXPRESABLE: ese script no ejecuta solo comandos fijos: lee la configuración actual con bcdedit /enum {current} (líneas 51-73), define funciones que leen y escriben el valor Shell de Winlogon (líneas 75 y siguientes) y define un SafeMode.json en una carpeta de recuperación (línea 34); el motor no tiene una acción que lea un valor, lo guarde y lo reponga. NO VERIFICADO: los comandos exactos de bcdedit (líneas 90-188) no se han transcrito aquí. Se mantiene Reversible con RestorePoint, Risk Medium y Confirmation Summary; el estado Exit es el inverso explícito del pin (SafeMode.psd1:28-33)."""
NET_TEXT = "Implementada con dos acciones de comando, en este orden: netsh winsock reset y netsh int ip reset; el pin solo avisa que hay que reiniciar el equipo."
STORE_TEXT = "Implementada con una acción de comando: wsreset.exe -i (vuelve a registrar los componentes de la tienda y actualiza en segundo plano su aplicación de compras, sin abrir la tienda); no reproduce la espera de la cola de instalación ni el inventario del pin."
NTP_TEXT = "Implementada con cinco acciones, en este orden: iniciar w32time; w32tm /config /update /manualpeerlist:pool.ntp.org,0x8 /syncfromflags:MANUAL; detener w32time; iniciar w32time; w32tm /resync."

REPORT_IDS = ["repair.dns-benchmark", "repair.environment-report", "repair.installed-appx-detection", "repair.package-log-summary", "repair.recent-logs", "repair.tweak-state-detection", "repair.system-health-check", "repair.winget-trust-verification"]
COMPLEX_IDS = ["repair.winget-reinstall", "repair.windows-installer-errors", "repair.process-explorer-install-removal", "repair.edge-state-detection", "repair.network-adapter-defaults", "repair.service-state-restoration", "repair.service-state-backup", "privacy.telemetry.no-telemetry-package"]
FIVE_IDS = ["repair.network-configuration-reset", "repair.microsoft-store-reset", "repair.ntp-fix", "repair.explorer-restart", "repair.safe-mode"]
IDS21 = REPORT_IDS + COMPLEX_IDS + FIVE_IDS

def load_base_notes():
    import pathlib, json
    p = pathlib.Path(__file__).with_name("stage12_base_notes.json")
    return json.loads(p.read_text(encoding="utf-8"))

BASE_NOTES = load_base_notes()

REPLACE_MAP = {}
for i in REPORT_IDS:
    REPLACE_MAP[i] = REPORT_TEXT
for i in COMPLEX_IDS:
    REPLACE_MAP[i] = COMPLEX_TEXT
REPLACE_MAP["repair.network-configuration-reset"] = NET_TEXT
REPLACE_MAP["repair.microsoft-store-reset"] = STORE_TEXT
REPLACE_MAP["repair.ntp-fix"] = NTP_TEXT
REPLACE_MAP["repair.explorer-restart"] = EXPLORER_TEXT
REPLACE_MAP["repair.safe-mode"] = SAFE_TEXT

CONFLICTS = {"repair.ntp-fix": "system.time.ntp-servers", "system.time.ntp-servers": "repair.ntp-fix"}


def build_edits():
    edits = {
        "repair.network-configuration-reset": {
            "state": "Implemented", "description": "Vuelve a registrar los componentes de la tienda de Microsoft y actualiza en segundo plano su aplicación de compras, sin abrir la tienda." if False else "Restablece Winsock y TCP/IP con los dos comandos de red de Windows. El estado anterior se puede consultar, pero la aplicación no lo repone por sí misma. Requiere reiniciar el equipo.",
            "technicalNote": "",  # se rellena abajo via reemplazar_frase
            "actions": [
                cmd(1, "Restablecer el catálogo Winsock", "netsh.exe", ["winsock", "reset"], 300),
                cmd(2, "Restablecer la pila TCP/IP", "netsh.exe", ["int", "ip", "reset"], 300)]},
        "repair.microsoft-store-reset": {
            "state": "Implemented", "description": STORE_DESC, "technicalNote": "",
            "actions": [cmd(1, "Registrar de nuevo los componentes de la tienda", "wsreset.exe", ["-i"], 300)]},
        "repair.explorer-restart": {"state": "Implemented", "technicalNote": "Acción shell ExplorerRefresh: cierra explorer.exe solo en la sesión actual (espera hasta 5 s a que termine), espera hasta 5 s a que Windows restaure el shell y, si no lo hizo y el proceso de EVO no es elevado, inicia explorer.exe desde la carpeta de Windows y espera hasta 15 s a que el shell vuelva. Si el proceso es elevado nunca inicia explorer.exe (dejaría un escritorio elevado): espera hasta 15 s más a que Windows lo relance y falla si no ocurre. Pin: Invoke-WinUtilExplorerUpdate.ps1:37-38 (taskkill /F /IM explorer.exe y luego Start-Process explorer.exe, sin esperas ni límite de sesión). Desviación declarada: EVO no lanza explorer.exe si Windows ya lo restauró (un segundo explorer.exe abre una ventana de carpeta, según el comentario del pin de Atlas en Invoke-AtlasUserShellRefresh.ps1) y limita el cierre a la sesión actual. Implemented con pruebas contra dobles; no verificado en una VM.", "actions": [{"type": "shell", "order": 1, "description": "Cerrar el Explorador de archivos y esperar a que Windows lo restaure", "operation": "ExplorerRefresh"}]},
        "repair.safe-mode": {"technicalNote": ""},
    }
    # Las technicalNote se generan via reemplazar_frase desde BASE_NOTES, no hardcodeadas
    for cid in IDS21:
        if cid == "repair.explorer-restart":
            continue  # DESVIACIÓN etapa 17: Implemented con shell, no se regenera desde base+replace
        if cid in BASE_NOTES:
            base = BASE_NOTES[cid]
            repl = REPLACE_MAP[cid]
            new_note = reemplazar_frase(base, repl)
            if cid in edits:
                edits[cid]["technicalNote"] = new_note
            else:
                edits[cid] = {"technicalNote": new_note}
    if NTP_IMPLEMENTED:
        # Sobrescribir ntp-fix con sus acciones específicas, pero manteniendo la nota ya generada
        ntp_note = edits["repair.ntp-fix"]["technicalNote"]
        edits["repair.ntp-fix"].update({
            "state": "Implemented", "technicalNote": ntp_note,
            "actions": [
                svc(1, "w32time: iniciar", "Start"),
                cmd(2, "Configurar el servidor de hora pool.ntp.org", "w32tm.exe",
                    ["/config", "/update", "/manualpeerlist:pool.ntp.org,0x8", "/syncfromflags:MANUAL"], 120),
                svc(3, "w32time: detener", "Stop"),
                svc(4, "w32time: iniciar de nuevo", "Start"),
                cmd(5, "Resincronizar la hora", "w32tm.exe", ["/resync"], 120)]})
    else:
        note = (BASE_NOTES["repair.ntp-fix"] + " " + NTP_REASON.strip()) if "repair.ntp-fix" in BASE_NOTES else ""
        edits["repair.ntp-fix"] = {"technicalNote": note}
    return edits


EDITS = build_edits()
REPLACE = REPLACE_MAP

EDITS = build_edits()
REPLACE = {i: REPORT_TEXT for i in REPORT_IDS}
REPLACE.update({i: COMPLEX_TEXT for i in COMPLEX_IDS})


def apply(data, found):
    for c in data["capabilities"]:
        cid = c["id"]
        if cid in EDITS:
            c.update(copy.deepcopy(EDITS[cid]))
            found.add(cid)
        elif cid in REPLACE:
            c["technicalNote"] = PHRASE.sub(REPLACE[cid], c.get("technicalNote") or "")
            found.add(cid)
        if cid in CONFLICTS:
            c["conflictsWith"] = sorted(set(c.get("conflictsWith") or []) | {CONFLICTS[cid]})
            found.add(cid)


def fmt_of(raw, data):
    for indent, ensure_ascii, tail in itertools.product((3, 2, 4), (False, True), ("\n", "")):
        if json.dumps(data, indent=indent, ensure_ascii=ensure_ascii) + tail == raw:
            return indent, ensure_ascii, tail
    return None


def main():
    check = "--check" in sys.argv
    if not NTP_IMPLEMENTED and not NTP_REASON.strip():
        print("BLOQUEO: NTP_IMPLEMENTED es False y NTP_REASON está vacío")
        return 2
    found, pending, left = set(), [], []
    for path in sorted(glob.glob("catalog/capabilities/*.json")):
        with open(path, encoding="utf-8", newline="") as fh:
            raw = fh.read()
        data = json.loads(raw)
        if "capabilities" not in data:
            continue
        new = copy.deepcopy(data)
        apply(new, found)
        if new != data:
            if check:
                pending.append(path)
            else:
                fmt = fmt_of(raw, data)
                if fmt is None:
                    print("FORMATO NO RECONOCIDO: " + path)
                    return 2
                indent, ensure_ascii, tail = fmt
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(json.dumps(new, indent=indent, ensure_ascii=ensure_ascii) + tail)
                print("escrito " + path)
        for c in new["capabilities"]:
            if PHRASE.search(c.get("technicalNote") or "") or PHRASE.search(c.get("description") or ""):
                left.append(c["id"])
    missing = (set(EDITS) | set(REPLACE) | set(CONFLICTS)) - found
    if missing:
        print("BLOQUEO: ids no encontrados: " + ", ".join(sorted(missing)))
        return 2
    if left:
        print("BLOQUEO: capacidades con la frase pendiente fuera de las listas: " + ", ".join(sorted(left)))
        return 2
    if check and pending:
        print("PENDIENTE de aplicar: " + ", ".join(pending))
        return 1
    print("OK ntp_implementado=" + str(NTP_IMPLEMENTED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
