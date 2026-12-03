#!/usr/bin/env bash
# Prueba visual (0.52.2): la mini al cerrarse un juego. Lanza el juego, pone MiniTube Dev en mini, avisa con una
# cuenta atrás y cierra el juego. Mira la tarjeta mientras se cierra: el vídeo debe desaparecer un momento y volver
# dentro del marco (antes bajaba y se salía). Registra las medidas en prueba-menu-juego.log.
# Uso: tools/prueba-menu-juego.sh [appid]   (por defecto TMNT Cowabunga 1659600)
set -e
APP="${1:-1659600}"; DIR="$(cd "$(dirname "$0")/.." && pwd)"; LOG="$DIR/prueba-menu-juego.log"
MT="$HOME/homebrew/qam-apps/ytmini-dev"
cdp() { python3 -I - "$1" <<'PY'
import sys, json, urllib.request, os
sys.path.insert(0, os.path.expanduser("~/Games/QAM/qam-rail/scripts")); import captura
t = next(p for p in json.load(urllib.request.urlopen("http://127.0.0.1:8080/json")) if p.get("title") == "SharedJSContext")
ws = captura._ws_class()(t["webSocketDebuggerUrl"]); print(captura._evaluar(ws, sys.argv[1]))
PY
}
toast() { cdp "(()=>{try{DFL.toaster.toast({title:'MiniTube prueba',body:'$1',duration:2500});}catch(e){}return 1})()" >/dev/null; }
echo "$(date +%T) inicio app=$APP" >>"$LOG"
cdp "(()=>{const u=window.SteamUIStore;if(u&&u.MainRunningAppID>0)return 'ya';SteamClient.Apps.RunGame('$APP','',-1,100);return 'lanzado'})()"
for _ in $(seq 1 60); do sleep 1; [ "$(cdp '(window.SteamUIStore||{}).MainRunningAppID>0')" = "True" ] && break; done
sleep 15
(cd "$MT" && timeout 30 ./launcher.sh mini >/dev/null)
sleep 4
for n in 5 4 3 2 1; do toast "El juego se cierra en $n… mira la mini"; sleep 1.2; done
cdp "(()=>{const T=window.__bvtr=window.__bvtr||[];window.__smp0=T.length;SteamClient.Apps.TerminateApp('$APP',false);return 1})()" >/dev/null
sleep 8
cdp "JSON.stringify((window.__bvtr||[]).slice(-25))" >>"$LOG"
echo "$(date +%T) fin" >>"$LOG"
toast "Prueba terminada"
echo "Listo. ¿Al cerrarse el juego el vídeo se salió del marco, o desapareció un momento y volvió bien?"
