# Offline pilot and next live test

- Start with the synthetic LeanCursor Sandbox, not a signed-in chat window. No real-channel posts, no unattended use.
- Policy first: exact destination, host approval for state-changing actions, one visual fallback per target window, fresh focus confirmation, and no typing over a draft. Keep sending unavailable in this prototype.
- The policy depends on trusted driver observations and an independent host approval. These unit tests are not a live adapter or a sandbox. A future adapter should revalidate the window/control immediately before input, expose narrow operations, verify effects, and avoid representing unverified background actions as a pass.
- Unlock the Dell and run the taskbar capture once. Check the output dimensions, visual correctness, and actual image delivery using synthetic content first. Do not log screenshot pixels, real titles, messages, or credentials.
- Use the same model, prompt, task and initial state in text-first and image conditions; alternate order. Record successful completion, screenshots verified delivered, bytes, raw and cached tokens, latency, and any unknowns. Report separately if an image was requested but not delivered. Do not claim savings if the workflows are not comparable.

Run from the sandbox folder: `python -B -m unittest -v test_focus_policy`.

