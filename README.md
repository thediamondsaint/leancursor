# LeanCursor

**Talk to your Windows PC without streaming your screen.**

LeanCursor is an early project for Hermes Agent. The goal is to use push-to-talk and an AI model to guide the mouse and type, while reading named Windows controls as text first. A small, targeted screenshot would be a fallback, not a video feed.

- [Project site](https://thediamondsaint.github.io/leancursor/)
- [Development roadmap](ROADMAP.md)
- [Open-source research and reuse plan](UPSTREAM.md)
- [Offline pilot and test plan](sandbox/offline-pilot.md)
- [Taskbar capture prototype](tools/taskbar-capture.md)

## Status

Hermes's built-in Windows driver has read a button label in a clean test window without a screenshot. LeanCursor itself is not yet installable. Voice-to-action, verified clicks and typing, and measured token savings are still ahead.

The prototype will start in a designated test window, verify action results, and stop on ambiguous targets. No continuous screen capture or unattended consequential actions are planned for the first version.
