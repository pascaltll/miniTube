#!/usr/bin/env bash
# Uso: tools/empaquetar.sh [version]            → dist/steam-ytmini-<version>.zip (estable: QAM la actualiza desde las releases de GitHub)
#      tools/empaquetar.sh --dev N [version]    → dist/steam-ytmini-dev-<version>-dev.N.zip (canal de desarrollo de QAM Rail, «MiniTube Dev»)
# También deja dist/SHA256SUMS (QAM Rail verifica la descarga con él) y el .sha256 de cada zip.
set -e
cd "$(dirname "$0")/.."
DEV=""
if [ "$1" = "--dev" ]; then DEV="$2"; shift 2; [ -n "$DEV" ] || { echo "falta el número: --dev N" >&2; exit 2; }; fi
V="${1:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' ytmini/__init__.py)}"
mkdir -p dist
if [ -n "$DEV" ]; then N="steam-ytmini-dev-$V-dev.$DEV"; ID=ytmini-dev; NAME="MiniTube Dev"; GROUP="Desarrollo"; VER="$V-dev.$DEV"
else N="steam-ytmini-$V"; ID=ytmini; NAME="MiniTube"; GROUP="Multimedia"; VER="$V"; fi
rm -f "dist/$N.zip"
TMP="$(mktemp -d)"; mkdir "$TMP/$ID"
cp -r LICENSE ytmini ytmini_tv.py launcher.sh install.sh requirements.txt assets docs tools tests README.md README.es.md CHANGELOG.md ytmini.json.example "$TMP/$ID/"
python3 - "$TMP/$ID/qam-app.json" "$ID" "$NAME" "$GROUP" "$VER" "$DEV" <<'PY'
import json, sys
out, app_id, name, group, ver, dev = sys.argv[1:]
m = {
    "schema": 1, "id": app_id, "name": name, "version": ver, "group": group,
    "description": ("Canal de desarrollo: versiones de prueba. Ajustes aparte; al abrirla se cierra la estable."
                    if dev else "YouTube TV en Steam: completa, ventana o mini flotando sobre el juego."),
    "launch": "launcher.sh", "launch_options": "", "install": "install.sh",
    "keep": ["ytmini.json", ".venv", "*.log", "crashes", "capturas", "reportes"],
    "actions": [{"label": "Mini", "args": "mini"}, {"label": "⏯", "args": "pp"}, {"label": "Cerrar", "args": "close"}],
    "art": {"capsule": "assets/capsule_portrait_600x900.png", "header": "assets/header_460x215.png",
            "hero": "assets/hero_1920x620.png", "logo": "assets/logo_1280x720.png", "icon": "assets/icon_512.png"},
    "min_qam_rail": "0.51.0",
}
if not dev:
    m["update"] = {"provider": "github-release", "repo": "pascaltll/miniTube", "asset": "steam-ytmini-[0-9]*.zip",
                   "checksum": "SHA256SUMS", "channel": "stable"}
json.dump(m, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
find "$TMP" -name __pycache__ -prune -exec rm -rf {} +
(cd "$TMP" && zip -qr "$OLDPWD/dist/$N.zip" "$ID")
(cd dist && sha256sum "$N.zip" > "$N.zip.sha256" && sha256sum steam-ytmini*.zip > SHA256SUMS)
rm -rf "$TMP"
echo "dist/$N.zip"
