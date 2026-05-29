export default function IncidentList({ incidents }) {
  return (
    <div style={styles.container}>
      {incidents.length === 0 && (
        <p style={styles.empty}>No incidents yet — the agent hasn't fired.</p>
      )}
      {incidents.map((inc, i) => (
        <div key={i} style={styles.card}>
          <div style={styles.header}>
            <span style={styles.badge}>🚨 INCIDENT</span>
            <span style={styles.time}>{inc.timestamp?.slice(0, 19).replace("T", " ")} UTC</span>
          </div>
          <div style={styles.service}>Service: {inc.troubled_service}</div>
          <div style={styles.report}>{inc.incident_report}</div>
        </div>
      ))}
    </div>
  );
}

const styles = {
  container: { background: "#1e2130", borderRadius: "12px", padding: "16px", maxHeight: "400px", overflowY: "auto" },
  empty: { color: "#64748b", fontSize: "13px", textAlign: "center", padding: "32px 0" },
  card: { background: "#0f1117", borderRadius: "8px", padding: "16px", marginBottom: "12px", border: "1px solid #1e2130" },
  header: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" },
  badge: { fontSize: "11px", background: "#7f1d1d", color: "#ef4444", padding: "4px 8px", borderRadius: "999px", fontWeight: "bold" },
  time: { fontSize: "11px", color: "#475569" },
  service: { fontSize: "12px", color: "#94a3b8", marginBottom: "8px" },
  report: { fontSize: "12px", color: "#cbd5e1", lineHeight: "1.6", whiteSpace: "pre-wrap" },
};