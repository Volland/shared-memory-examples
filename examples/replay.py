"""Small, single-process model of the manual replay service boundary."""
import unittest


# @tg: implements:: [[openflow:delivery-replay#R1]]
# @tg: implements:: [[openflow:delivery-replay#SC-001]]
def request_replay(job, states, queue):
    if states[job] != "unsent":
        return "Replay unavailable: delivery is " + states[job]
    states[job] = "queued"
    queue.append(job)
    return "Queued"


class ReplayTests(unittest.TestCase):
    # @tg: verifies:: [[openflow:delivery-replay#R1]]
    def test_repeat_request_for_unsent_job(self):
        states, queue = {"job-1": "unsent"}, []
        self.assertEqual(request_replay("job-1", states, queue), "Queued")
        self.assertEqual(request_replay("job-1", states, queue),
                         "Replay unavailable: delivery is queued")
        self.assertEqual(queue, ["job-1"])

    # @tg: verifies:: [[openflow:delivery-replay#SC-001]]
    # @tg: verifies:: [[openflow:delivery-replay#R1]]
    def test_direct_request_for_unknown_delivery(self):
        states, queue = {"job-1": "unknown"}, ["another-job"]
        self.assertEqual(request_replay("job-1", states, queue),
                         "Replay unavailable: delivery is unknown")
        self.assertEqual(queue, ["another-job"])


if __name__ == "__main__":
    unittest.main()
