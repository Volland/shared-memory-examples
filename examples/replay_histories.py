"""Check the replay queue for every two-job request history up to length four."""
from itertools import product

from replay import request_replay


def check_history(initial, requests):
    expected = [
        job for job in dict.fromkeys(requests) if initial[job] == "unsent"
    ]
    states = initial.copy()
    queue = []
    for job in requests:
        request_replay(job, states, queue)
    if queue != expected:
        raise AssertionError(
            f"{initial=}, {requests=}: expected {expected}, observed {queue}"
        )


if __name__ == "__main__":
    jobs = ("A", "B")
    checked = 0
    for starting_states in product(("unsent", "unknown"), repeat=len(jobs)):
        initial = dict(zip(jobs, starting_states))
        for length in range(5):
            for requests in product(jobs, repeat=length):
                check_history(initial, requests)
                checked += 1
    print(f"Checked {checked} request histories.")
