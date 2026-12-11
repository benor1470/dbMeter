import java.sql.*;
import java.util.*;
import java.util.concurrent.atomic.*;

/**
 * Correctness of RAMSQL's in-kernel pk path (ci/kernel_pk_check.py runs it inside the attachment).
 * The lookup is size-scaling's pk statement, prepared as dbMeter's JDBC driver prepares it. Every answer is compared
 * with the table as the server holds it, after commits by another session, for absent keys, and while a writer keeps
 * changing rows (each answer must be one committed row: name always matches val, val never goes back).
 *
 *     java -cp postgresql.jar ci/KernelPkCheck.java PORT SIZE LOOKUPS
 */
public class KernelPkCheck {
    static final String URL = "jdbc:postgresql://127.0.0.1:%d/ramsql?sslmode=disable";
    static long failures = 0, lookups = 0;

    static void fail(String message) {
        if (failures++ < 20) System.out.println("FAIL " + message);
    }

    static Object[] lookup(PreparedStatement ps, int id) throws SQLException {
        ps.setInt(1, id);
        lookups++;
        try (ResultSet rs = ps.executeQuery()) {
            if (!rs.next()) return null;
            Object[] row = {rs.getInt(1), rs.getInt(2), rs.getInt(3), rs.getString(4)};
            if (rs.next()) fail("two rows for id " + id);
            return row;
        }
    }

    public static void main(String[] args) throws Exception {
        int port = Integer.parseInt(args[0]), size = Integer.parseInt(args[1]), count = Integer.parseInt(args[2]);
        String table = "t_" + size, url = String.format(URL, port);
        Connection reader = DriverManager.getConnection(url, "postgres", "");
        Connection writer = DriverManager.getConnection(url, "postgres", "");
        Map<Integer, Object[]> expected = new HashMap<>();
        try (Statement st = writer.createStatement(); ResultSet rs = st.executeQuery("SELECT id, grp, val, name FROM " + table)) {
            while (rs.next()) expected.put(rs.getInt(1), new Object[]{rs.getInt(1), rs.getInt(2), rs.getInt(3), rs.getString(4)});
        }
        PreparedStatement ps = reader.prepareStatement("SELECT id, grp, val, name FROM " + table + " WHERE id = ?");
        Random random = new Random(42);

        // 1. Point reads, including keys past the end and below the first.
        for (int i = 0; i < count; i++) {
            int id = random.nextInt(size + 100) - 50;
            Object[] got = lookup(ps, id), want = expected.get(id);
            if (!Arrays.equals(got, want)) fail("read id " + id + " got " + Arrays.toString(got) + " want " + Arrays.toString(want));
        }

        // 2. Another session commits; the next read must see it.
        PreparedStatement update = writer.prepareStatement("UPDATE " + table + " SET val = ?, name = ? WHERE id = ?");
        PreparedStatement delete = writer.prepareStatement("DELETE FROM " + table + " WHERE id = ?");
        PreparedStatement insert = writer.prepareStatement("INSERT INTO " + table + " (id, grp, val, name) VALUES (?, ?, ?, ?)");
        for (int i = 0; i < 2000; i++) {
            int id = 1 + random.nextInt(size);
            Object[] row = expected.get(id);
            lookup(ps, id);
            int val = 2_000_000 + i;
            update.setInt(1, val); update.setString(2, "u" + val); update.setInt(3, id); update.executeUpdate();
            Object[] changed = {id, row[1], val, "u" + val};
            if (!Arrays.equals(lookup(ps, id), changed)) fail("after update id " + id);
            delete.setInt(1, id); delete.executeUpdate();
            if (lookup(ps, id) != null) fail("after delete id " + id);
            insert.setInt(1, id); insert.setInt(2, (Integer) row[1]); insert.setInt(3, (Integer) row[2]); insert.setString(4, (String) row[3]);
            insert.executeUpdate();
            if (!Arrays.equals(lookup(ps, id), row)) fail("after reinsert id " + id);
        }

        // 3. A writer keeps committing; every answer must be one committed version, never older than one seen.
        int hot = Math.min(64, size);
        AtomicBoolean stop = new AtomicBoolean();
        AtomicLong writes = new AtomicLong();
        Thread thread = new Thread(() -> {
            try (Connection own = DriverManager.getConnection(url, "postgres", "");
                 PreparedStatement up = own.prepareStatement("UPDATE " + table + " SET val = ?, name = ? WHERE id = ?")) {
                int val = 3_000_000;
                while (!stop.get()) {
                    val++;
                    up.setInt(1, val); up.setString(2, "c" + val); up.setInt(3, 1 + (val % hot)); up.executeUpdate();
                    writes.incrementAndGet();
                }
            } catch (SQLException e) {
                fail("writer: " + e);
            }
        });
        thread.start();
        int[] seen = new int[hot + 1];
        long deadline = System.nanoTime() + 5_000_000_000L;
        while (System.nanoTime() < deadline) {
            int id = 1 + random.nextInt(hot);
            Object[] got = lookup(ps, id);
            if (got == null) { fail("concurrent id " + id + " missing"); continue; }
            int val = (Integer) got[2];
            String name = (String) got[3];
            boolean committed = name.equals("c" + val) || name.equals("u" + val) || Arrays.equals(got, expected.get(id));
            if (!committed) fail("concurrent id " + id + " torn " + Arrays.toString(got));
            if (val < seen[id]) fail("concurrent id " + id + " went back " + val + " < " + seen[id]);
            seen[id] = Math.max(seen[id], val);
        }
        stop.set(true);
        thread.join();
        System.out.println("lookups=" + lookups + " concurrent_writes=" + writes.get() + " failures=" + failures);
        System.exit(failures == 0 ? 0 : 1);
    }
}
