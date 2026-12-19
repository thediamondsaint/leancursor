# LeanCursor roadmap

LeanCursor is an early prototype for voice-driven Windows control through Hermes. The goal is to use AI reasoning without sending a continuous screen feed. No release or token-savings claim yet.

## 0. Establish the baseline

- [x] Verify the existing Hermes Windows driver can identify a named button in an isolated window without a screenshot.
- [ ] Verify click and short-text typing under normal approval rules, then independently confirm both effects in the target window.
- [ ] Prove that stop, ambiguous targets, target-window changes and rejected input all fail safely.

## 1. Connect voice

- [ ] Reuse Hermes push-to-talk: no always-on microphone or continuous screen streaming in the prototype.
- [ ] Test a spoken command in the sandbox: “Click the test button and type ‘test complete.’”
- [ ] Record whether transcription was correct, the intended target was selected, and the result was independently verified.

## 2. Measure the trade-off

- [ ] Compare the same tasks on the same Hermes version, model/version/provider, Windows app and initial state, with equivalent prompts and approval rules. Start each run in a fresh session; separate cold and warm results or alternate conditions to reduce cache/order bias.
- [ ] Baseline: screenshot-based inspection; verify images actually reach the model. Candidate: text-first named controls, smallest legible screenshot only when needed, no automatic extra images if the next step does not require them. Keep scope to test windows.
- [ ] Log success or failure, screenshots sent, image sizes and bytes, tool calls, latency, input/output tokens, cached input tokens and provider-reported cost where available. Report raw and cached token figures separately; no percentage claim if images or usage telemetry cannot be verified.
- [ ] Repeat each condition across routine Windows controls and at least one genuinely visual task. Report the exceptions and prefer correctness to fewer calls.

## 3. Package a private pilot

- [ ] Start with a scoped Hermes tool or plug-in using the existing Windows driver. First pilot stays local, disabled by default, with no extra remote desktop service.
- [ ] Authorize a designated window and verify its identity before every action. Stop if focus, target reference, or meaning changes; take a fresh observation instead of guessing. Keep process-wide permissions and unintended apps out of scope.
- [ ] Verify a stop control; retain approvals for actions that send, delete, spend, publish, grant access, or affect accounts. Do not bypass host approval or safety systems. Treat UI text as untrusted.
- [ ] Keep credentials, real screenshots, test transcripts, and logs out of the repo. Disclose what the configured model provider receives; use synthetic test data. No private data in public releases.
