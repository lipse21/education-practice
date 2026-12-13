# -*- coding: utf-8 -*-
"""Генерация диаграмм для отчёта: BPMN, ER, блок-схемы, UML."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, Circle, FancyArrowPatch

OUT = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 9

EDGE = "#1f3b57"
FILL = "#eef4fb"
FILL2 = "#fdf3e3"


def new_ax(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("saved", name)


def rbox(ax, cx, cy, w, h, text, fc=FILL, fs=9, style="round,pad=0.02,rounding_size=0.08"):
    p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                       boxstyle=style, linewidth=1.2,
                       edgecolor=EDGE, facecolor=fc, mutation_aspect=1)
    ax.add_patch(p)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#111")


def rect(ax, cx, cy, w, h, text, fc=FILL, fs=9):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, linewidth=1.2,
                           edgecolor=EDGE, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#111")


def diamond(ax, cx, cy, w, h, text, fc=FILL2, fs=8.5):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy),
                          (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, linewidth=1.2, edgecolor=EDGE, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#111")


def oval(ax, cx, cy, w, h, text, fc="#e8f5e9", fs=9):
    p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                       boxstyle="round,pad=0.02,rounding_size=0.25",
                       linewidth=1.2, edgecolor=EDGE, facecolor=fc)
    ax.add_patch(p)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)


def pgram(ax, cx, cy, w, h, text, fc="#f3e8fd", fs=9):
    sk = 0.18
    ax.add_patch(Polygon([(cx - w / 2 + sk, cy + h / 2), (cx + w / 2 + sk, cy + h / 2),
                          (cx + w / 2 - sk, cy - h / 2), (cx - w / 2 - sk, cy - h / 2)],
                         closed=True, linewidth=1.2, edgecolor=EDGE, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)


def event(ax, cx, cy, r=0.16, end=False, label=None, fs=8):
    ax.add_patch(Circle((cx, cy), r, linewidth=2.4 if end else 1.4,
                        edgecolor=EDGE, facecolor="#e8f5e9" if not end else "#fde8e8"))
    if label:
        ax.text(cx, cy - r - 0.12, label, ha="center", va="top", fontsize=fs)


def arrow(ax, p1, p2, dashed=False, label=None, lx=0, ly=0.12,
          conn=None, color=EDGE, fs=8):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=13,
                        linewidth=1.2, color=color,
                        linestyle=(0, (4, 3)) if dashed else "solid",
                        connectionstyle=conn or "arc3,rad=0",
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly
        ax.text(mx, my, label, ha="center", va="bottom", fontsize=fs, color=color)


# ---------------------------------------------------------------- BPMN
fig, ax = new_ax(14, 7.4)
# пул и дорожки
ax.add_patch(Rectangle((0.2, 0.3), 13.6, 6.8, fill=False, linewidth=1.6, edgecolor=EDGE))
ax.add_patch(Rectangle((0.2, 3.7), 13.6, 3.4, fill=False, linewidth=1.0, edgecolor=EDGE))
ax.add_patch(Rectangle((0.2, 0.3), 0.5, 6.8, fill=False, linewidth=1.0, edgecolor=EDGE))
ax.text(0.45, 5.4, "Студия-разработчик", rotation=90, ha="center", va="center", fontsize=10)
ax.text(0.45, 2.0, "Издатель", rotation=90, ha="center", va="center", fontsize=10)

event(ax, 1.15, 5.4, label="Начало")
rbox(ax, 2.7, 5.4, 2.1, 0.95, "Подготовить сборку\nи отчёт о тестировании")
rbox(ax, 5.35, 5.4, 2.0, 0.95, "Передать сборку\nиздателю")
rbox(ax, 10.6, 5.4, 2.2, 0.95, "Устранить замечания\nи доработать сборку")

rbox(ax, 5.35, 2.0, 2.0, 0.95, "Проверить критерии\nприёмки")
diamond(ax, 7.85, 2.0, 1.9, 1.35, "Критерии\nвыполнены?")
rbox(ax, 10.6, 2.85, 2.2, 0.9, "Принять сборку,\nподписать акт")
event(ax, 12.9, 2.85, r=0.17, end=True, label="Конец")
rbox(ax, 10.6, 1.05, 2.2, 0.9, "Вернуть замечания\nстудии")

arrow(ax, (1.31, 5.4), (1.65, 5.4))
arrow(ax, (3.75, 5.4), (4.35, 5.4))
arrow(ax, (5.35, 4.92), (5.35, 2.48), dashed=True, label="сборка + отчёт", lx=0.75, ly=0)
arrow(ax, (6.35, 2.0), (6.9, 2.0))
arrow(ax, (8.8, 2.35), (9.5, 2.75), label="да", lx=-0.1, ly=0.15)
arrow(ax, (11.7, 2.85), (12.73, 2.85))
arrow(ax, (8.8, 1.65), (9.5, 1.2), label="нет", lx=-0.1, ly=-0.3)
ax.plot([11.7, 13.3, 13.3], [1.05, 1.05, 5.4], color=EDGE, lw=1.2, linestyle=(0, (4, 3)))
arrow(ax, (13.3, 5.4), (11.7, 5.4), dashed=True, label="замечания", lx=-0.75, ly=0.1)
ax.plot([10.6, 10.6, 2.7], [5.88, 6.6, 6.6], color=EDGE, lw=1.2)
arrow(ax, (2.7, 6.6), (2.7, 5.88))
save(fig, "bpmn_acceptance.png")

# ---------------------------------------------------------------- ER
fig, ax = new_ax(13.5, 8.6)


def entity(ax, cx, cy, w, title, attrs, fs=8.6):
    h = 0.42 + 0.26 * len(attrs) + 0.12
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, linewidth=1.3,
                           edgecolor=EDGE, facecolor="white"))
    ax.add_patch(Rectangle((cx - w / 2, cy + h / 2 - 0.42), w, 0.42, linewidth=1.3,
                           edgecolor=EDGE, facecolor=FILL))
    ax.text(cx, cy + h / 2 - 0.21, title, ha="center", va="center",
            fontsize=9.5, fontweight="bold")
    for i, a in enumerate(attrs):
        ax.text(cx - w / 2 + 0.12, cy + h / 2 - 0.42 - 0.13 - 0.26 * (i + 0.5) + 0.13,
                a, ha="left", va="center", fontsize=fs)
    return h


h1 = entity(ax, 2.0, 7.0, 3.0, "PROJECT",
            ["id PK", "name", "publisher", "contract_date"])
h2 = entity(ax, 6.8, 7.0, 3.4, "MILESTONE",
            ["id PK", "project_id FK", "kind (alpha/beta/gold)", "name",
             "due_date", "required_progress", "status"])
h3 = entity(ax, 11.4, 7.0, 3.0, "CRITERION",
            ["id PK", "milestone_id FK", "name", "is_critical"])
h4 = entity(ax, 6.8, 2.6, 3.4, "BUILD",
            ["id PK", "milestone_id FK", "version", "build_date", "status"])
h5 = entity(ax, 11.4, 2.6, 3.2, "BUILD_CRITERION",
            ["build_id PK, FK", "criterion_id PK, FK", "is_met"])
h6 = entity(ax, 2.0, 2.6, 3.0, "ACCEPTANCE",
            ["id PK", "build_id FK", "accepted_at", "decision", "comment"])

arrow(ax, (3.5, 7.0), (5.1, 7.0), label="1 : N", ly=0.12)
arrow(ax, (8.5, 7.0), (9.9, 7.0), label="1 : N", ly=0.12)
arrow(ax, (6.8, 5.82), (6.8, 3.52), label="1 : N", lx=0.45, ly=0)
arrow(ax, (8.5, 2.6), (9.8, 2.6), label="1 : N", ly=0.12)
arrow(ax, (11.4, 6.21), (11.4, 3.26), label="1 : N", lx=0.5, ly=0)
arrow(ax, (5.1, 2.6), (3.5, 2.6), label="1 : N", ly=0.12)
save(fig, "er_logical.png")

# ---------------------------------------------------------------- блок-схема 1
fig, ax = new_ax(8, 11.5)
oval(ax, 4, 10.9, 2.2, 0.6, "Начало")
pgram(ax, 4, 9.9, 4.6, 0.75, "Ввод: milestone, его последняя сборка")
rect(ax, 4, 8.85, 4.6, 0.75, "met := 0; total := число критериев")
diamond(ax, 4, 7.7, 3.0, 1.15, "total = 0?")
rect(ax, 6.6, 7.7, 2.0, 0.7, "progress := 0")
rect(ax, 4, 6.35, 5.0, 0.95, "Для каждого критерия:\nесли выполнен в сборке, met := met + 1")
rect(ax, 4, 5.15, 4.2, 0.7, "progress := met / total × 100")
pgram(ax, 4, 4.1, 3.4, 0.7, "Вывод: progress")
oval(ax, 4, 3.1, 2.2, 0.6, "Конец")

arrow(ax, (4, 10.6), (4, 10.28))
arrow(ax, (4, 9.52), (4, 9.23))
arrow(ax, (4, 8.47), (4, 8.28))
arrow(ax, (5.5, 7.7), (5.6, 7.7), label="да", ly=0.1)
arrow(ax, (4, 7.12), (4, 6.83), label="нет", lx=0.3, ly=-0.05)
arrow(ax, (6.6, 7.35), (6.6, 4.1), conn="arc3,rad=0")
arrow(ax, (6.6, 4.1), (5.7, 4.1))
arrow(ax, (4, 5.87), (4, 5.5))
arrow(ax, (4, 4.8), (4, 4.45))
arrow(ax, (4, 3.75), (4, 3.4))
save(fig, "flowchart_progress.png")

# ---------------------------------------------------------------- блок-схема 2
fig, ax = new_ax(9.5, 13.5)
oval(ax, 4.4, 12.9, 2.2, 0.6, "Начало")
pgram(ax, 4.4, 11.95, 5.6, 0.8, "Ввод: сборка, milestone,\nрезультаты проверки критериев")
rect(ax, 4.4, 10.85, 5.6, 0.8, "Найти невыполненные\nобязательные критерии")
diamond(ax, 4.4, 9.6, 3.6, 1.3, "Есть невыполненные\nобязательные?")
rect(ax, 7.7, 9.6, 2.6, 0.8, "Добавить причину\nотказа")
rect(ax, 4.4, 8.25, 4.6, 0.7, "Вычислить прогресс сборки")
diamond(ax, 4.4, 7.0, 3.6, 1.3, "Прогресс ниже\nпорога milestone?")
rect(ax, 7.7, 7.0, 2.6, 0.8, "Добавить причину\nотказа")
diamond(ax, 4.4, 5.5, 3.0, 1.2, "Причины\nотказа есть?")
pgram(ax, 2.2, 4.0, 3.4, 0.85, "Вывод: сборка отклонена,\nсписок причин")
pgram(ax, 6.6, 4.0, 3.0, 0.85, "Вывод: сборка принята")
oval(ax, 4.4, 2.7, 2.2, 0.6, "Конец")

arrow(ax, (4.4, 12.6), (4.4, 12.35))
arrow(ax, (4.4, 11.55), (4.4, 11.25))
arrow(ax, (4.4, 10.45), (4.4, 10.25))
arrow(ax, (6.2, 9.6), (6.4, 9.6), label="да", ly=0.1)
arrow(ax, (4.4, 8.95), (4.4, 8.6), label="нет", lx=0.32, ly=-0.05)
arrow(ax, (7.7, 9.2), (7.7, 8.25), conn="arc3,rad=0")
arrow(ax, (7.7, 8.25), (6.7, 8.25))
arrow(ax, (4.4, 7.9), (4.4, 7.65))
arrow(ax, (6.2, 7.0), (6.4, 7.0), label="да", ly=0.1)
arrow(ax, (4.4, 6.35), (4.4, 6.1), label="нет", lx=0.32, ly=-0.05)
arrow(ax, (7.7, 6.6), (7.7, 5.5), conn="arc3,rad=0")
arrow(ax, (7.7, 5.5), (5.9, 5.5))
arrow(ax, (3.2, 5.1), (2.2, 4.45), label="да", lx=-0.3, ly=0.05)
arrow(ax, (5.6, 5.1), (6.6, 4.45), label="нет", lx=0.35, ly=0.05)
arrow(ax, (2.2, 3.57), (3.9, 2.85))
arrow(ax, (6.6, 3.57), (4.9, 2.85))
save(fig, "flowchart_accept.png")

# ---------------------------------------------------------------- UML
fig, ax = new_ax(14, 9.5)


def uml(ax, cx, cy, w, title, fields, methods, stereotype=None, abstract=False):
    lines_f = len(fields)
    lines_m = len(methods)
    h = 0.5 + 0.24 * lines_f + 0.24 * lines_m + 0.38 + (0.25 if stereotype else 0)
    top = cy + h / 2
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, linewidth=1.3,
                           edgecolor=EDGE, facecolor="white"))
    ty = top - 0.25
    if stereotype:
        ax.text(cx, ty, stereotype, ha="center", va="center", fontsize=8, style="italic")
        ty -= 0.25
    ax.text(cx, ty, title, ha="center", va="center", fontsize=9.5,
            fontweight="bold", style="italic" if abstract else "normal")
    y = top - (0.5 + (0.25 if stereotype else 0))
    ax.plot([cx - w / 2, cx + w / 2], [y, y], color=EDGE, lw=1.0)
    for f in fields:
        y -= 0.24
        ax.text(cx - w / 2 + 0.1, y, f, ha="left", va="center", fontsize=8)
    ax.plot([cx - w / 2, cx + w / 2], [y - 0.12, y - 0.12], color=EDGE, lw=1.0)
    y -= 0.12
    for m in methods:
        y -= 0.24
        ax.text(cx - w / 2 + 0.1, y, m, ha="left", va="center", fontsize=8)
    return (cx, cy, w, h)


def tri(ax, x, y):
    ax.add_patch(Polygon([(x, y), (x - 0.1, y - 0.2), (x + 0.1, y - 0.2)],
                         closed=True, facecolor="white", edgecolor=EDGE, linewidth=1.2))


acc = uml(ax, 11.6, 8.3, 3.4, "Acceptable", [], ["accept(Build): AcceptanceResult"],
          stereotype="«interface»")
rep = uml(ax, 2.4, 8.3, 3.2, "Reportable", [], ["report(LocalDate): String"],
          stereotype="«interface»")
ms = uml(ax, 7.0, 7.6, 3.6, "Milestone",
         ["- name: String", "- dueDate: LocalDate", "- criteria: List<Criterion>"],
         ["requiredProgress(): double", "addCriterion(Criterion)"], abstract=True)
al = uml(ax, 4.2, 5.3, 2.3, "AlphaMilestone", [], ["requiredProgress(): 50"])
be = uml(ax, 7.0, 5.3, 2.3, "BetaMilestone", [], ["requiredProgress(): 80"])
go = uml(ax, 9.8, 5.3, 2.3, "GoldMilestone", [], ["requiredProgress(): 100"])
bu = uml(ax, 7.0, 3.0, 3.8, "Build",
         ["- version: String", "- buildDate: LocalDate", "- results: Map<Criterion, Boolean>"],
         ["progress(): double", "unmet(): List<Criterion>", "criticalUnmet(): List<Criterion>"])
pu = uml(ax, 11.6, 3.0, 3.2, "Publisher", ["- name: String"], ["accept(Build): AcceptanceResult"])
pr = uml(ax, 2.4, 3.0, 3.4, "Project",
         ["- name: String", "- milestones: List<Milestone>", "- builds: List<Build>"],
         ["milestoneStatus(Milestone): String", "overdue(LocalDate): List<String>",
          "report(LocalDate): String"])
cr = uml(ax, 8.6, 1.0, 2.6, "Criterion", ["- name: String", "- critical: boolean"],
         ["isCritical(): boolean"])
ar = uml(ax, 11.9, 1.0, 3.2, "AcceptanceResult",
         ["- accepted: boolean", "- reasons: List<String>"], ["decision(): String"])

# наследование: общая шина
for child in (al, be, go):
    cx, cy, w, h = child
    ax.plot([cx, cx], [cy + h / 2, 6.2], color=EDGE, lw=1.2)
ax.plot([4.2, 9.8], [6.2, 6.2], color=EDGE, lw=1.2)
ax.plot([7.0, 7.0], [6.2, ms[1] - ms[3] / 2], color=EDGE, lw=1.2)
tri(ax, 7.0, ms[1] - ms[3] / 2)

# реализация интерфейсов
ax.plot([pu[0], pu[0]], [pu[1] + pu[3] / 2, acc[1] - acc[3] / 2],
        color=EDGE, lw=1.2, linestyle=(0, (4, 3)))
tri(ax, acc[0], acc[1] - acc[3] / 2)
ax.plot([pr[0], pr[0]], [pr[1] + pr[3] / 2, rep[1] - rep[3] / 2],
        color=EDGE, lw=1.2, linestyle=(0, (4, 3)))
tri(ax, rep[0], rep[1] - rep[3] / 2)

# ассоциации
arrow(ax, (pr[0] + pr[2] / 2, 3.0), (bu[0] - bu[2] / 2, 3.0), label="1..*", ly=0.12)
ax.plot([pr[0] - pr[2] / 2, 0.35, 0.35], [3.0, 3.0, 7.35], color=EDGE, lw=1.2)
arrow(ax, (0.35, 7.35), (ms[0] - ms[2] / 2, 7.35), label="1..*", lx=1.6, ly=0.15)
arrow(ax, (5.6, bu[1] + bu[3] / 2), (5.6, ms[1] - ms[3] / 2), label="milestone", lx=-0.55, ly=1.0)
arrow(ax, (7.8, bu[1] - bu[3] / 2), (8.4, cr[1] + cr[3] / 2), label="results", lx=-1.1, ly=0)
arrow(ax, (pu[0], pu[1] - pu[3] / 2), (ar[0], ar[1] + ar[3] / 2), dashed=True,
      label="создаёт", lx=0.6, ly=0)
save(fig, "uml_classes.png")

print("done")