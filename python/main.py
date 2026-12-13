"""Демонстрационный сценарий: расчёт прогресса, приёмка сборок, отчёт."""

import os

import tracker

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_data.json")


def main():
    data = tracker.load_data(DATA_PATH)
    today = data["today"]

    print("=== Прогресс milestone по последним сборкам ===")
    for m in data["milestones"]:
        print("%s: %.1f%% (порог %d%%)"
              % (m["name"], tracker.milestone_progress(data, m["id"]),
                 m["required_progress"]))

    print()
    print("=== Решения о приёмке сборок ===")
    for b in data["builds"]:
        d = tracker.accept_build(data, b["id"])
        print("Сборка %s (%s): %s" % (d["version"], d["milestone"], d["decision"]))
        for r in d["reasons"]:
            print("  причина: " + r)

    print()
    print("=== Просроченные milestone на %s ===" % today)
    overdue = tracker.overdue_milestones(data, today)
    print(", ".join(overdue) if overdue else "нет")

    print()
    print("=== Отчёт для издателя ===")
    print(tracker.project_report(data, today))


if __name__ == "__main__":
    main()