"""What the support console offers for a job, and what the service does with it."""
import unittest

from replay import request_replay


# @tg: implements:: [[decisions#Replay only unsent jobs]]
def console_actions(state):
    """The actions an operator sees for a job in this state."""
    if state == "unsent":
        return ["Replay"]
    if state == "unknown":
        return ["Investigate receipt"]
    return []


class MergedRevisionTests(unittest.TestCase):
    """The two checks from the collision exercise, run on one revision."""

    def test_console_offers_no_replay_for_unknown_job(self):
        self.assertEqual(console_actions("unknown"), ["Investigate receipt"])

    def test_console_and_service_agree_for_every_state(self):
        for state in ("unsent", "queued", "unknown"):
            states, queue = {"job-1": state}, []
            offered = "Replay" in console_actions(state)
            accepted = request_replay("job-1", states, queue) == "Queued"
            self.assertEqual(offered, accepted, state)


if __name__ == "__main__":
    unittest.main()
