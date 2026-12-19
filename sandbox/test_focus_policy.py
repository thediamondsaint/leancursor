from dataclasses import replace
import unittest
from focus_policy import Action as A, Guard, Observation, Target

T = Target("Synthetic chat", "#dev", 43, 115)
BASE = Observation(T, 1)

class GuardTests(unittest.TestCase):
    def test_click_can_get_focus_without_previous_keyboard_focus(self):
        guard = Guard(T, draft_intent=True)
        self.assertTrue(guard.check(A.CLICK_FIELD, BASE, host_approved=True)[0])
        obs = replace(BASE, frame=2, focused_field=True)
        self.assertTrue(guard.check(A.TYPE_DRAFT, obs, host_approved=True)[0])

    def test_changed_channel_stops(self):
        o = replace(BASE, target=replace(T, destination="#different"))
        self.assertFalse(Guard(T).check(A.WINDOW_IMAGE, o)[0])

    def test_ambiguous_window(self):
        self.assertFalse(Guard(T).check(A.WINDOW_IMAGE, replace(BASE,target_matches=2))[0])

    def test_locked_desktop(self):
        self.assertFalse(Guard(T).check(A.TASKBAR_IMAGE,replace(BASE,unlocked=False,visible=False))[0])

    def test_do_not_restore_visible_window(self):
        self.assertFalse(Guard(T).check(A.RESTORE,BASE,host_approved=True)[0])

    def test_restore_approval(self):
        self.assertFalse(Guard(T).check(A.RESTORE,replace(BASE,visible=False))[0])

    def test_text_first_no_image(self):
        self.assertFalse(Guard(T).check(A.WINDOW_IMAGE, BASE)[0])

    def test_one_image_fallback(self):
        g = Guard(T, draft_intent=True)
        o = replace(BASE,named_field=False)
        self.assertTrue(g.check(A.WINDOW_IMAGE,o)[0])
        self.assertFalse(g.check(A.WINDOW_IMAGE,replace(o,frame=2))[0])

    def test_visual_field_unique_before_click(self):
        g = Guard(T,draft_intent=True)
        o = replace(BASE,named_field=False)
        self.assertTrue(g.check(A.WINDOW_IMAGE,o)[0])
        self.assertTrue(g.check(A.CLICK_FIELD,replace(o,frame=2,visual_field_unique=True),host_approved=True)[0])

    def test_stale_focus_rejected(self):
        g = Guard(T,draft_intent=True)
        self.assertTrue(g.check(A.CLICK_FIELD,BASE,host_approved=True)[0])
        self.assertFalse(g.check(A.TYPE_DRAFT,replace(BASE,focused_field=True),host_approved=True)[0])

    def test_focus_must_be_on_field(self):
        g = Guard(T,draft_intent=True)
        self.assertTrue(g.check(A.CLICK_FIELD,BASE,host_approved=True)[0])
        self.assertFalse(g.check(A.TYPE_DRAFT,replace(BASE,frame=2),host_approved=True)[0])

    def test_existing_draft_untouched(self):
        self.assertFalse(Guard(T,draft_intent=True).check(A.CLICK_FIELD,replace(BASE,draft_empty=False),host_approved=True)[0])

    def test_no_click_when_inspecting(self):
        self.assertFalse(Guard(T).check(A.CLICK_FIELD,BASE,host_approved=True)[0])

    def test_prototype_never_sends(self):
        self.assertFalse(Guard(T,draft_intent=True).check(A.SEND,BASE,host_approved=True)[0])

if __name__ == "__main__":
    unittest.main()

