# Changelog

## 0.53.3
- Typing with Steam's keyboard really reaches YouTube: keys go straight to the view via CDP (`Input.dispatchKeyEvent`) instead of `SteamClient.Input`, which went to whatever had focus — and tapping the keyboard gives focus to Steam, so nothing arrived.
- While the keyboard is open the view is short and wide and YouTube TV (fixed 16:9) shrank with black bars; now it is told it has a 16:9 screen of the same width, so the search box, suggestions and letters show at normal size (the lower part stays hidden behind the keyboard). Restored when the keyboard closes or on mini.
- Closing with ✕ could leave Steam stuck on «Loading YouTube TV…»: in the half second before quitting, the watchdog recreated the view and the process then exited. Now nothing recreates the view once stopping.
- Steam's whole UI could crash («An error occurred while rendering this content», `TypeError: null.SetFocus` in `CBrowserViewWindowFocusCoordinator.SetBrowserViewFocus`) when the view's container got focus after the view had been destroyed. The coordinator now tolerates a null view (probe.js).
- The first letter typed with Steam's keyboard was lost: Leanback drops the first key after a touch (it only switches from pointer to keyboard mode; same as the old `escribir` command). A neutral Shift is sent first, and again after a pause; keys go out in order from their own thread.
- Exiting YouTube TV (Back on home, or Backspace repeated on an empty search) calls `window.close()`, which destroyed the view under Steam's mounted window and crashed Steam's whole UI. It now closes MiniTube cleanly.
- Stopping MiniTube also removes the «Loading YouTube TV…» card if it was showing.

## 0.53.2
- Steam's keyboard opens by itself when YouTube's search opens (its letter grid appears) and closes when leaving it; before it only came up with the ⌨ button, so it looked like typing did not work. Window/fullscreen only. Voice search confirmed by the user with an external mic.

## 0.53.1
- Voice search: Steam denies `getUserMedia` inside its web views (NotAllowedError even with the permission «granted»). The page now replaces it with its own stream fed by MiniTube, which records the default microphone with PipeWire (`parec`, 16 kHz mono) only while YouTube listens (max 20 s) and sends it in 100 ms chunks; nothing is stored. If the system mic is muted it is unmuted only while listening and muted again afterwards. Checked on the Ally: YouTube shows «Speak now…», receives audio and stops after ~8 s of silence. On this Ally the built-in digital mic is not exposed by the kernel (no ACP card; only the headset jack input, which is noise when nothing is plugged in), so speech needs a headset, USB or Bluetooth mic — unconfirmed with one.
- Keyboard button (⌨): Steam's on-screen keyboard typed into Steam's own focused element, so nothing reached YouTube's search. It now opens bound to the MiniTube window with its own `onTextEntered`: every key (letters, digits, space, Backspace, Enter, arrows; accents dropped) is sent to the view as a real key. Checked on the Ally: typed «chavo del ocho» and Enter searched.

## 0.53.0
- Playback speed with the gamepad (idea from VacuumTube, MIT; own code): in the window, while a video plays, **LB** −0.25×, **RB** +0.25×, **View** toggles 1× ⇄ last speed (0.25×–2×). A small «1.25×» badge shows top-left. Only while watching and never with a text box focused. The gamepad buttons become the keys A/D/P inside the page (checked on the Ally with the real gamepad).
- `doctor` and `kill` only look at their own channel's daemon: with MiniTube Dev open, the stable `doctor` reported «a daemon process is not responding».
- `tools/instalar.sh` accepts a zip path relative to where it is called.

## 0.52.2
- Mini over a game: when the game closes (or starts) Steam stops drawing itself as an overlay and the native view jumped down out of the card frame for a moment, although its coordinates did not change (measured every 25 ms). The video is now hidden during that transition (1.6 s) and placed again when it comes back (checked on the Ally: it disappears for a moment and returns inside the frame).
- Window mode: the fit is recomputed every 60 ms instead of 300 ms; opening Steam's menu during a game shrank the free space at once and the frame overflowed by ~20 px for 0.2 s.

## 0.52.1
- Mini card + QAM Rail panel (496 px wide): the card was shifted the full panel width and ended off-screen (x = -44). Its right edge now sits next to the panel and it shrinks if it does not fit (measured on the Ally: x 16, 86 %).
- With QAM Rail open the mini view no longer uses Steam's `hideForModals` (the panel counts as a modal). Checked on the Ally with a game running: the card works (the composite capture shows the video black whenever Steam is drawn as an overlay; that is a limit of the capture, not of MiniTube).

## 0.52.0
- Two channels in QAM Rail, like Forgeinator: the stable one (`ytmini`, group Multimedia) updates itself from GitHub releases (`qam-app.json` with `update`, verified with `SHA256SUMS`); the development one (`ytmini-dev`, «MiniTube Dev», group Desarrollo) installs from `tools/empaquetar.sh --dev N`.
- Each channel has its own port (8799 / 8798) and systemd unit (`ytmini-tv` / `ytmini-tv-dev`); opening one closes the other (both create the same Steam view).
- Releases now include `SHA256SUMS`. Repo: `main` = releases, `dev` = work in progress.
- Window (normal) mode fits again: Steam reserves 40 px on top of the web view for a URL bar we do not use (YouTube sat lower than the frame) and 84vh plus the dialog padding did not fit above Steam's footer (YouTube overflowed the frame by 41 px). The height is now taken from the real free space and the view starts at the top of the frame.
- YouTube TV's CSP blocked the injected `<style>`, so `ocultar_barras` and `zoom` did nothing (horizontal scrollbars under every row). CSS now goes through a constructed stylesheet (`adoptedStyleSheets`).
- The overlay buttons no longer cover the YouTube logo: they sit to its left.

## 0.51.1
- Close no longer leaves YouTube running: `close` pauses and, after `cierre_inactivo_min` (default 10) minutes idle, the daemon stops itself.
- After the device wakes from suspend the watcher pauses playback and re-checks (rebuilds) the view.
- Quality changes are idempotent: repeated "fit"/mode changes no longer re-request the stream (less audio/video stutter on mode change).
- Rail mode: handoff to the mini needs a double Left and is ignored while typing, so it no longer steals the D-pad in the chat or plugin column.
- Fix: the in-game flag overwrote the game-volume variable (`__bvgame`); renamed. `bench` prints one JSON line.

## 0.51.0
- QAM Rail support: the mini card shifts and the panel-only interaction works with QAM Rail's own panel **and** the classic Steam QAM (auto-detected, see docs/QAM_RAIL.md).
- New `qam` command (which panel drives the card) and `bench` / `bench quick` (latency, CPU, open time, verdict vs budgets, log in `diag/perf-ytmini.jsonl`).
- `ultimo` now reports the open duration (`ms`). Tests in `tests/`.

## 0.50.0
- New interaction model for the mini over a game: it only reacts while the QAM is open (normal touch); with the QAM closed it is locked (padlock). With the QAM open, Left from the main column focuses the mini (D-pad moves, A pauses, L1/R1 size, B returns). With no game running it behaves normally. Experimental: game detection and main-column detection.
- Closing (X) in normal mode now ends everything: pauses audio, destroys the view and stops the daemon. The Steam shortcut opens it again.
- Animated loading card in the app's style and an in-page splash; faster open (polling every 0.5 s).
- Elegant notice when launched in desktop mode (no Steam Big Picture / CEF).
- `report`: diagnostic report with redacted data (nothing is sent). Crash capture in `crashes/`.
- `update`: apply a zip or download the latest GitHub release; keeps your configuration; no need to run install.sh again.
- `key` and `page` commands for Shorts experiments; up/down buttons in mini with vertical video; `mini_shorts` (experimental).
- Launcher, messages, report and docs in English; Spanish command names kept as aliases.

## 0.49
- Per-window `fit` quality, touch-drag in move mode.
