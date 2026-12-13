package tracker;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/** Проект контрактной разработки: milestone-план, сборки, издатель. */
public class Project implements Reportable {
    private final String name;
    private final Publisher publisher;
    private final LocalDate contractDate;
    private final List<Milestone> milestones = new ArrayList<>();
    private final List<Build> builds = new ArrayList<>();

    public Project(String name, Publisher publisher, LocalDate contractDate) {
        this.name = name;
        this.publisher = publisher;
        this.contractDate = contractDate;
    }

    public void addMilestone(Milestone milestone) {
        milestones.add(milestone);
    }

    public void addBuild(Build build) {
        builds.add(build);
    }

    public List<Milestone> getMilestones() {
        return milestones;
    }

    public List<Build> getBuilds() {
        return builds;
    }

    public String getName() {
        return name;
    }

    public Publisher getPublisher() {
        return publisher;
    }

    public LocalDate getContractDate() {
        return contractDate;
    }

    private List<Build> buildsOf(Milestone milestone) {
        List<Build> list = new ArrayList<>();
        for (Build b : builds) {
            if (b.getMilestone() == milestone) {
                list.add(b);
            }
        }
        Collections.sort(list, new Comparator<Build>() {
            @Override
            public int compare(Build a, Build b) {
                return b.getBuildDate().compareTo(a.getBuildDate());
            }
        });
        return list;
    }

    public Build latestBuild(Milestone milestone) {
        List<Build> list = buildsOf(milestone);
        return list.isEmpty() ? null : list.get(0);
    }

    public double progress(Milestone milestone) {
        Build last = latestBuild(milestone);
        return last == null ? 0 : last.progress();
    }

    public String milestoneStatus(Milestone milestone) {
        List<Build> list = buildsOf(milestone);
        for (Build b : list) {
            if (publisher.accept(b).isAccepted()) {
                return "принят";
            }
        }
        return list.isEmpty() ? "в работе" : "на доработке";
    }

    public List<String> overdue(LocalDate today) {
        List<String> names = new ArrayList<>();
        for (Milestone m : milestones) {
            if (m.getDueDate().isBefore(today) && !"принят".equals(milestoneStatus(m))) {
                names.add(m.getName());
            }
        }
        return names;
    }

    @Override
    public String report(LocalDate today) {
        StringBuilder sb = new StringBuilder();
        sb.append("Проект: ").append(name)
          .append(" (издатель: ").append(publisher.getName()).append(")\n");
        sb.append("Дата отчёта: ").append(today).append("\n");
        for (Milestone m : milestones) {
            sb.append(String.format(Locale.US,
                    "Milestone %s: прогресс %.1f%%, срок %s, статус %s%n",
                    m.getName(), progress(m), m.getDueDate(), milestoneStatus(m)));
        }
        for (Build b : builds) {
            AcceptanceResult r = publisher.accept(b);
            sb.append("Сборка ").append(b.getVersion())
              .append(" (").append(b.getMilestone().getName()).append("): ")
              .append(r.decision()).append("\n");
            for (String reason : r.getReasons()) {
                sb.append("  - ").append(reason).append("\n");
            }
        }
        List<String> overdue = overdue(today);
        if (overdue.isEmpty()) {
            sb.append("Просроченных milestone нет");
        } else {
            sb.append("Просроченные milestone: ").append(String.join(", ", overdue));
        }
        return sb.toString();
    }
}