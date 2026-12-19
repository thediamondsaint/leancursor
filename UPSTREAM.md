# Upstream projects worth studying

Reviewed 2026-12-19. These are sources and design references, not bundled dependencies. No upstream code has been copied into LeanCursor in this pass.

| Project | What to reuse or study | License boundary |
|---|---|---|
| [Cua Driver](https://github.com/trycua/cua/tree/main/libs/cua-driver) | Keep the Windows driver Hermes already provides. Study its original capture IDs and scoped observations so every visual click uses the exact still-current image rather than cached coordinates. | [Driver: MIT](https://github.com/trycua/cua/blob/main/LICENSING.md). The optional perception extension includes an AGPL-3.0-only detector; do not bundle that extension for this pilot. |
| [OpenSky](https://github.com/Abhishek764/opensky) | Adopt its configurable screenshot width, retained-image count, and tool-step budget as design references. LeanCursor should further avoid any screenshot when a named control is usable; capture once when needed, then use one fresh verification image only if required. | [MIT](https://github.com/Abhishek764/opensky/blob/main/LICENSE). Check the exact source and dependencies before copying. |
| [Windows Skydive](https://github.com/DollarAkshay/Windows-Skydive) | Study accessibility-first action routing, explicit screenshot sizing, and skip-post-input-capture options. Compare its Windows target selection on a synthetic app before considering a second driver. | [MIT repo](https://github.com/DollarAkshay/Windows-Skydive/blob/master/LICENSE). Do not assume the bundled Microsoft runtime has the repo's license. No Tailscale or extra remote control service in the pilot. |
| [LocalDive](https://github.com/EschatiaLabs/localdive) | Study the separate speech and desktop interfaces, push-to-talk/off modes, and recording actuators in its tests. Keep Hermes voice for the first pilot; investigate local speech if network or provider cost is a real problem. | [Apache-2.0 project](https://github.com/EschatiaLabs/localdive/blob/main/LICENSE); individual model weights and voices have their own terms. |

## Adoption order

1. Keep working through the existing Cua Driver. Use an exact application/window/channel identity and bind a visual click to a fresh observation. Fail closed on an old image.
2. Implement a small image budget with controls for screenshot size and action count. Record capture count and confirm which images reached the model. Do not benchmark on a signed-in chat.
3. Separate microphone, transcription and desktop actions. Start with push-to-talk and a distinct inspect/draft mode. Test local speech only if it solves a demonstrated need.
4. If copying any source, pin the commit and file, verify its license and dependencies, preserve required copyright/license/NOTICE text, and document what changed. Do not redistribute binaries, assets or model weights until their separate terms are checked.
