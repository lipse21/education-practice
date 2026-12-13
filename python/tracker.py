"""Процедурная реализация учёта milestone-сборок и приёмки игры издателем.

Данные хранятся в словарях и списках (загружаются из JSON),
логика оформлена отдельными функциями без классов.
"""

import json


def load_data(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_milestone(data, milestone_id):
    for m in data["milestones"]:
        if m["id"] == milestone_id:
            return m
    raise KeyError("milestone %s not found" % milestone_id)


def find_build(data, build_id):
    for b in data["builds"]:
        if b["id"] == build_id:
            return b
    raise KeyError("build %s not found" % build_id)


def milestone_progress(data, milestone_id):
    """Процент выполненных критериев milestone по последней сборке."""
    milestone = find_milestone(data, milestone_id)
    builds = [b for b in data["builds"] if b["milestone_id"] == milestone_id]
    if not builds:
        return 0.0
    last_build = max(builds, key=lambda b: b["build_date"])
    criteria = milestone["criteria"]
    met = 0
    for c in criteria:
        if last_build["results"].get(str(c["id"]), False):
            met += 1
    if not criteria:
        return 0.0
    return met / len(criteria) * 100


def check_build(data, build_id):
    """Проверка сборки по критериям milestone: какие не выполнены."""
    build = find_build(data, build_id)
    milestone = find_milestone(data, build["milestone_id"])
    unmet = []
    critical_unmet = []
    for c in milestone["criteria"]:
        ok = build["results"].get(str(c["id"]), False)
        if not ok:
            unmet.append(c["name"])
            if c["critical"]:
                critical_unmet.append(c["name"])
    met = len(milestone["criteria"]) - len(unmet)
    total = len(milestone["criteria"])
    progress = met / total * 100 if total else 0.0
    return {
        "build_id": build_id,
        "version": build["version"],
        "progress": progress,
        "unmet": unmet,
        "critical_unmet": critical_unmet,
    }


def accept_build(data, build_id):
    """Решение о приёмке сборки: порог milestone + обязательные критерии."""
    build = find_build(data, build_id)
    milestone = find_milestone(data, build["milestone_id"])
    check = check_build(data, build_id)
    reasons = []
    if check["critical_unmet"]:
        reasons.append("не выполнены обязательные критерии: "
                       + "; ".join(check["critical_unmet"]))
    if check["progress"] < milestone["required_progress"]:
        reasons.append("прогресс %.1f%% ниже порога %d%%"
                       % (check["progress"], milestone["required_progress"]))
    accepted = not reasons
    return {
        "build_id": build_id,
        "version": build["version"],
        "milestone": milestone["name"],
        "decision": "принята" if accepted else "отклонена",
        "reasons": reasons,
    }


def milestone_status(data, milestone_id):
    """Статус milestone по решениям по его сборкам."""
    builds = [b for b in data["builds"] if b["milestone_id"] == milestone_id]
    for b in sorted(builds, key=lambda b: b["build_date"], reverse=True):
        decision = accept_build(data, b["id"])
        if decision["decision"] == "принята":
            return "принят"
    if builds:
        return "на доработке"
    return "в работе"


def overdue_milestones(data, today):
    """Milestone с прошедшим сроком, которые ещё не приняты."""
    result = []
    for m in data["milestones"]:
        if m["due_date"] < today and milestone_status(data, m["id"]) != "принят":
            result.append(m["name"])
    return result


def project_report(data, today):
    """Текстовый отчёт о состоянии проекта для издателя."""
    lines = []
    p = data["project"]
    lines.append("Проект: %s (издатель: %s)" % (p["name"], p["publisher"]))
    lines.append("Дата отчёта: %s" % today)
    for m in data["milestones"]:
        lines.append("Milestone %s: прогресс %.1f%%, срок %s, статус %s"
                     % (m["name"], milestone_progress(data, m["id"]),
                        m["due_date"], milestone_status(data, m["id"])))
    for b in data["builds"]:
        d = accept_build(data, b["id"])
        lines.append("Сборка %s (%s): %s" % (d["version"], d["milestone"], d["decision"]))
        for r in d["reasons"]:
            lines.append("  - " + r)
    overdue = overdue_milestones(data, today)
    if overdue:
        lines.append("Просроченные milestone: " + ", ".join(overdue))
    else:
        lines.append("Просроченных milestone нет")
    return "\n".join(lines)