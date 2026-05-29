export default function ServiceCard({ data }) {
  const healthy = data.status === "healthy";
  const total = data.successes + data.failures;
  const failRate = total > 0 ? ((data.failures / total) * 100).toFixed(1) : "0.0";

  return (
    <div style={{ ...styles.card, borderColor: healthy ? "#22c55e" : "#ef4444" }}>
      <div style={styles.top}>
        <span style={styles.name}>{data.service}</span>
        <span style={{ ...styles.badge, background: healthy ? "#166534" : "#7f1d1d", color: healthy ? "#22c55e" : "#ef4444" }}>
          {healthy ? "● HEALTHY" : "● DEGRADED"}
        </span>
      </div>
      <div style={styles.stats}>
        <div style={styles.stat}>
          <span style={styles.statLabel}>Successes</span>
          <span style={styles.statValue}>{data.successes}</span>
        </div>
        <div style={styles.stat}>
          <span style={styles.statLabel}>Failures</span>
          {/* Fixed the syntax error below (added 'style') */}
          <span style={{ ...styles.statValue, color: "#ef4444" }}>{data.failures}</span>
        </div>
        <div style={styles.stat}>
          <span style={styles.statLabel}>Fail Rate</span>
          <span style={styles.statValue}>{failRate}%</span>
        </div>
      </div>
    </div>
  );
}

const styles = {
  card: { background: "#1e2130", border: "1px solid", borderRadius: "12px", padding: "20px", minWidth: "220px", flex: 1 },
  top: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" },
  name: { fontSize: "14px", fontWeight: "bold", color: "#fff" },
  badge: { fontSize: "11px", padding: "4px 8px", borderRadius: "999px", fontWeight: "bold" },
  stats: { display: "flex", gap: "16px" },
  stat: { display: "flex", flexDirection: "column", gap: "4px" },
  statLabel: { fontSize: "11px", color: "#64748b" },
  statValue: { fontSize: "18px", fontWeight: "bold", color: "#fff" },
};