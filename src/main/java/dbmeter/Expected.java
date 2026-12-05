package dbmeter;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * An expected result set from a CSV file with a header row, compared by value (1.50 == 1.5, NULL != "").
 * Parsed once and immutable, so load workers can share one instance and compare every execution.
 */
final class Expected {
    private static final int MAX_DIFFS = 5;

    final Path file;
    final boolean ordered;
    private final List<String> header;
    private final List<List<String>> rows;
    private final List<String> keys = new ArrayList<>();
    private final Map<String, Integer> counts = new HashMap<>();

    private Expected(Path file, boolean ordered, List<String> header, List<List<String>> rows) {
        this.file = file;
        this.ordered = ordered;
        this.header = header;
        this.rows = rows;
        for (List<String> r : rows) {
            String k = CheckRunner.key(r);
            keys.add(k);
            counts.merge(k, 1, Integer::sum);
        }
    }

    /** Loads the CSV; a missing or empty file is a configuration error. */
    static Expected load(Path file, boolean ordered) throws IOException {
        if (!Files.isRegularFile(file)) {
            throw new ConfigException("expected CSV not found: " + file);
        }
        List<List<String>> data = Csv.read(file);
        if (data.isEmpty()) {
            throw new ConfigException("expected CSV is empty (it needs a header row): " + file);
        }
        return new Expected(file, ordered, data.get(0), new ArrayList<>(data.subList(1, data.size())));
    }

    int rowCount() {
        return rows.size();
    }

    /** Differences between the actual result and this expectation; empty when they match. */
    List<String> diff(List<String> columns, List<List<String>> actual) {
        List<String> out = new ArrayList<>();
        if (header.size() != columns.size()) {
            out.add("expected " + header.size() + " column(s) " + header + ", got " + columns.size() + " " + columns);
            return out;
        }
        for (int i = 0; i < header.size(); i++) {
            if (header.get(i) == null || !header.get(i).equalsIgnoreCase(columns.get(i))) {
                out.add("column " + (i + 1) + ": expected '" + header.get(i) + "', got '" + columns.get(i) + "'");
            }
        }
        if (rows.size() != actual.size()) {
            out.add("expected " + rows.size() + " row(s), got " + actual.size());
        }
        if (ordered) {
            int diffs = 0;
            for (int i = 0; i < Math.max(rows.size(), actual.size()) && diffs < MAX_DIFFS; i++) {
                List<String> a = i < actual.size() ? actual.get(i) : null;
                if (i >= rows.size() || a == null || !keys.get(i).equals(CheckRunner.key(a))) {
                    out.add("row " + (i + 1) + ": expected " + CheckRunner.show(i < rows.size() ? rows.get(i) : null)
                            + ", got " + CheckRunner.show(a));
                    diffs++;
                }
            }
        } else {
            Map<String, Integer> balance = new LinkedHashMap<>(counts);
            Map<String, List<String>> shown = new HashMap<>();
            for (int i = 0; i < rows.size(); i++) {
                shown.putIfAbsent(keys.get(i), rows.get(i));
            }
            for (List<String> a : actual) {
                String k = CheckRunner.key(a);
                shown.putIfAbsent(k, a);
                balance.merge(k, -1, Integer::sum);
            }
            int missing = 0;
            int unexpected = 0;
            for (Map.Entry<String, Integer> e : balance.entrySet()) {
                int n = e.getValue();
                if (n > 0 && missing++ < MAX_DIFFS) {
                    out.add("missing row" + (n > 1 ? " (x" + n + ")" : "") + ": " + CheckRunner.show(shown.get(e.getKey())));
                } else if (n < 0 && unexpected++ < MAX_DIFFS) {
                    out.add("unexpected row" + (n < -1 ? " (x" + -n + ")" : "") + ": " + CheckRunner.show(shown.get(e.getKey())));
                }
            }
        }
        return out;
    }
}
