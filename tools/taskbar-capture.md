# Taskbar capture prototype

From this project on an unlocked Windows desktop, run `powershell.exe -NoProfile -File .\tools\Get-LeanCursorTaskbar.ps1`. Use `-InspectOnly` for geometry and visibility checks with no pixel capture, or `-SelfTest` for a synthetic PNG test with no desktop access. `-MaxWidth` defaults to 1280 and never upscales. The tool reports a temporary PNG path and source/output sizes; PNGs stay outside the repository. Do not send a real capture to a model or third party unless that is in scope, and do not use image coordinates against an old capture.

The tool samples for obstruction and verifies the primary taskbar rectangle before and after capture. It cannot prove every screen pixel is unobstructed. No clicks, typing, network calls, secondary-monitor capture, or lock-screen bypass. This prototype is not registered as a Hermes tool yet. Synthetic scaling/PNG test passed; live capture awaits an unlocked Dell.
