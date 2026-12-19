"""LeanCursor offline safety policy. No UI, network, or approval implementation."""
from dataclasses import dataclass
from enum import Enum, auto


class Action(Enum):
    RESTORE = auto()
    TASKBAR_IMAGE = auto()
    WINDOW_IMAGE = auto()
    CLICK_FIELD = auto()
    TYPE_DRAFT = auto()
    SEND = auto()


@dataclass(frozen=True)
class Target:
    app: str
    destination: str
    pid: int
    window: int


@dataclass(frozen=True)
class Observation:
    target: Target
    frame: int
    unlocked: bool = True
    visible: bool = True
    target_matches: int = 1
    named_field: bool = True
    visual_field_unique: bool = False
    focused_field: bool = False
    draft_empty: bool = True
    taskbar_button_unique: bool = False


class Guard:
    """Consumes fresh trusted driver snapshots; never accept booleans from the model."""

    def __init__(self, target, *, draft_intent=False):
        self.target = target
        self.draft_intent = draft_intent
        self.last_frame = -1
        self.used = set()
        self.stopped = False

    def stop(self, why):
        self.stopped = True
        return False, why

    def check(self, action, obs, *, host_approved=False):
        if self.stopped:
            return False, "run already stopped"
        if not obs.unlocked:
            return self.stop("desktop locked")
        if obs.target_matches != 1 or obs.target != self.target:
            return self.stop("wrong or ambiguous app, window, or destination")
        if obs.frame <= self.last_frame:
            return self.stop("stale observation")
        if action in self.used:
            return self.stop("action budget exhausted")
        if action == Action.SEND:
            return self.stop("sending is unavailable in the draft prototype")
        if action in (Action.RESTORE, Action.CLICK_FIELD, Action.TYPE_DRAFT) and not host_approved:
            return self.stop("normal host approval required")
        if action == Action.RESTORE and obs.visible:
            return self.stop("already visible; do not toggle or hide it")
        if action == Action.TASKBAR_IMAGE and obs.visible:
            return self.stop("visible target does not need taskbar capture")
        if action in (Action.WINDOW_IMAGE, Action.CLICK_FIELD, Action.TYPE_DRAFT) and not obs.visible:
            return self.stop("target window not visible")
        if action == Action.WINDOW_IMAGE and obs.named_field:
            return self.stop("named field available; no screenshot needed")
        if action in (Action.CLICK_FIELD, Action.TYPE_DRAFT) and not self.draft_intent:
            return self.stop("inspect-only request")
        if action == Action.CLICK_FIELD and (not obs.draft_empty or not (
                obs.named_field or (obs.visual_field_unique and Action.WINDOW_IMAGE in self.used))):
            return self.stop("composer ambiguous or draft already exists")
        if action == Action.TYPE_DRAFT and (
                Action.CLICK_FIELD not in self.used or not obs.focused_field or not obs.draft_empty):
            return self.stop("field focus or empty draft not verified")
        self.last_frame = obs.frame
        self.used.add(action)
        return True, "allowed by offline policy; driver must recheck immediately before acting"

