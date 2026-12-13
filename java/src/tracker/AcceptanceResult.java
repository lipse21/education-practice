package tracker;

import java.util.List;

/** Решение издателя по сборке. */
public class AcceptanceResult {
    private final Build build;
    private final boolean accepted;
    private final List<String> reasons;

    public AcceptanceResult(Build build, boolean accepted, List<String> reasons) {
        this.build = build;
        this.accepted = accepted;
        this.reasons = reasons;
    }

    public boolean isAccepted() {
        return accepted;
    }

    public List<String> getReasons() {
        return reasons;
    }

    public String decision() {
        return accepted ? "принята" : "отклонена";
    }

    public Build getBuild() {
        return build;
    }
}