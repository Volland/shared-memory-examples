"""Score the shared space from two small logs. The sample data is invented.

Run from the repository root:  python3 examples/measure/shared_space.py

handoff_drills.csv: one row per ten-minute handoff drill.
pulse.csv: one row per person per week, from three pulse questions.
Read the numbers as trends for a team. They are no basis for ranking people.
"""
import csv
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def drills():
    rows = load("handoff_drills.csv")
    print("Handoff drills: recovered the decision, its owner and its check, unaided")
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    for date in sorted(by_date):
        group = by_date[date]
        full = sum(
            r["found_decision"] == r["named_owner"] == r["named_check"] == "yes"
            for r in group
        )
        print(f"  {date}  {full} of {len(group)}")
    broken = Counter(r["first_broken_link"] for r in rows if r["first_broken_link"])
    print("  First broken link: "
          + ", ".join(f"{link} {count}" for link, count in broken.most_common()))
    misleading = [r for r in rows if r["misleading_success"] == "yes"]
    print(f"  Confident answers from the wrong record: {len(misleading)}")
    return rows


def pulse():
    rows = load("pulse.csv")
    print("\nPulse: per week, across the team")
    by_week = defaultdict(list)
    for row in rows:
        by_week[row["week"]].append(row)
    result = {}
    for week in sorted(by_week):
        group = by_week[week]
        to_ai = sum(int(r["asked_ai_instead_of_colleague"]) for r in group)
        asked = sum(int(r["asked_by_a_colleague"]) for r in group)
        open_about_ai = sum(r["comfortable_disclosing_ai"] == "yes" for r in group)
        workslop = sum(int(r["received_workslop"]) for r in group)
        ratio = to_ai / max(asked, 1)
        result[week] = ratio
        print(f"  {week}  asking ratio {ratio:.1f} "
              f"({to_ai} questions to an agent, {asked} from a colleague); "
              f"disclosure {open_about_ai} of {len(group)}; workslop {workslop}")
    return result


if __name__ == "__main__":
    rows = drills()
    ratios = pulse()
    weeks = sorted(ratios)
    assert len(rows) == 8
    assert ratios[weeks[-1]] < ratios[weeks[0]]
    print("\nThe asking ratio fell between the first and last week in the sample.")
