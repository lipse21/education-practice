package tracker;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Издатель: принимает сборки по порогам milestone и обязательным критериям. */
public class Publisher implements Acceptable {
    private final String name;

    public Publisher(String name) {
        this.name = name;
    }

    public String getName() {
        return name;
    }

    @Override
    public AcceptanceResult accept(Build build) {
        List<String> reasons = new ArrayList<>();
        List<Criterion> criticalUnmet = build.criticalUnmet();
        if (!criticalUnmet.isEmpty()) {
            StringBuilder names = new StringBuilder();
            for (Criterion c : criticalUnmet) {
                if (names.length() > 0) {
                    names.append("; ");
                }
                names.append(c.getName());
            }
            reasons.add("не выполнены обязательные критерии: " + names);
        }
        double required = build.getMilestone().requiredProgress();
        if (build.progress() < required) {
            reasons.add(String.format(Locale.US, "прогресс %.1f%% ниже порога %.0f%%",
                    build.progress(), required));
        }
        return new AcceptanceResult(build, reasons.isEmpty(), reasons);
    }
}