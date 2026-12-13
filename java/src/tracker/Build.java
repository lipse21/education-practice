package tracker;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Сборка игры и результаты проверки критериев её milestone. */
public class Build {
    private final String version;
    private final LocalDate buildDate;
    private final Milestone milestone;
    private final Map<Criterion, Boolean> results = new LinkedHashMap<>();

    public Build(String version, LocalDate buildDate, Milestone milestone) {
        this.version = version;
        this.buildDate = buildDate;
        this.milestone = milestone;
    }

    public void setResult(Criterion criterion, boolean met) {
        results.put(criterion, met);
    }

    public String getVersion() {
        return version;
    }

    public LocalDate getBuildDate() {
        return buildDate;
    }

    public Milestone getMilestone() {
        return milestone;
    }

    public double progress() {
        List<Criterion> criteria = milestone.getCriteria();
        if (criteria.isEmpty()) {
            return 0;
        }
        int met = 0;
        for (Criterion c : criteria) {
            if (Boolean.TRUE.equals(results.get(c))) {
                met++;
            }
        }
        return met * 100.0 / criteria.size();
    }

    public List<Criterion> unmet() {
        List<Criterion> list = new ArrayList<>();
        for (Criterion c : milestone.getCriteria()) {
            if (!Boolean.TRUE.equals(results.get(c))) {
                list.add(c);
            }
        }
        return list;
    }

    public List<Criterion> criticalUnmet() {
        List<Criterion> list = new ArrayList<>();
        for (Criterion c : unmet()) {
            if (c.isCritical()) {
                list.add(c);
            }
        }
        return list;
    }
}