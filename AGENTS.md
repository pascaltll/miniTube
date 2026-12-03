# MiniTube (ytmini) — guía para agentes

Reproductor de YouTube TV dentro de Steam (Big Picture + Decky): demonio Python que habla CDP con el CEF de Steam. Repo `pascaltll/miniTube`.
Responde en español. Lee `docs/FICHA_TECNICA.md` (arquitectura) y `docs/QAM_RAIL.md`.

## Ramas y versiones
- `dev` = trabajo; `main` = lo publicado. Una etiqueta `vX.Y.Z` en `main` publica la release (la estable de QAM Rail se actualiza sola desde ella): solo con permiso.
- `ytmini/__init__.py` lleva la versión; entrada en `CHANGELOG.md` por versión.
- Zips: `tools/empaquetar.sh` (estable) y `tools/empaquetar.sh --dev N` (canal de desarrollo «MiniTube Dev», id `ytmini-dev`). Se instalan desde QAM Rail («Instalar desde .zip») o desde la terminal: `tools/instalar.sh <zip>` / `--dev N` / `--ultimo` (misma tubería: copia anterior en `.previous/`, `install.sh`, vuelta atrás si falla).
- Las dos copias pueden estar instaladas: puertos 8799/8798, servicios `ytmini-tv`/`ytmini-tv-dev`; al abrir una se cierra la otra.

## Pruebas
- `python3 -m pytest -q tests` · `node --test tests/mini_rail.test.js` · `bash -n launcher.sh install.sh`.

## Capturas
- `python3 ~/Games/QAM/qam-rail/scripts/capax.py` (compuesto) ve la vista de YouTube en el menú de Steam, pero la deja en **negro** cuando Steam se dibuja como capa (QAM abierto o juego en marcha). No es un fallo: pregunta al usuario qué ve. `launcher.sh geo` da la geometría real.

## Reglas
- No subas `ytmini.json` (ajustes del usuario), registros, capturas ni reportes.
- VacuumTube (MIT): solo ideas o código con su aviso. DeckWebBrowser/Hooandee (GPL-3.0): solo ideas.
- No reinicies Steam ni Decky sin preguntar. Lo no comprobado en la Ally se dice «sin confirmar».
