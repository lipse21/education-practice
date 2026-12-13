package tracker;

/** Тот, кто принимает сборки: издатель или его представитель. */
public interface Acceptable {
    AcceptanceResult accept(Build build);
}