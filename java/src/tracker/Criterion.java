package tracker;

/** Критерий приёмки milestone. */
public class Criterion {
    private final String name;
    private final boolean critical;

    public Criterion(String name, boolean critical) {
        this.name = name;
        this.critical = critical;
    }

    public String getName() {
        return name;
    }

    public boolean isCritical() {
        return critical;
    }
}