export default function EventFeed({ events }) {
  return (
    <div style={styles.feed}>
      {events.length === 0 && <p style={styles.empty}>No events yet — trigger some payments!</p>}
      {events.map((e, i) => {
        const failed = e.event?.includes("failed");
        return (
          <div key={i} style={{ ...styles.event, borderLeftColor: failed ? "#ef4444" : "#22c55e" }}>
            <div style={styles.top}>
              <span style={styles.service}>{e.service}</span>
              <span style={styles.time}>{e.timestamp?.slice(11, 19)} UTC</span>
            </div>
            <div style={{ ...styles.eventType, color: failed ? "#ef4444" : "#22c55e" }}>
              {e.event}
            </div>
            {e.error && <div style={styles.error}>{e.error}</div>}
          </div>
        );
      })}
    </div>
  );
}

const styles = {
  feed: { background: "#1e2130", borderRadius: "12px", padding: "16px", maxHeight: "400px", overflowY: "auto" },
  empty: { color: "#64748b", fontSize: "13px", textAlign: "center", padding: "32px 0" },
  event: { borderLeft: "3px solid", paddingLeft: "12px", marginBottom: "12px" },
  top: { display: "flex", justifyContent: "space-between", marginBottom: "4px" },
  service: { fontSize: "12px", fontWeight: "bold", color: "#94a3b8" },
  time: { fontSize: "11px", color: "#475569" },
  eventType: { fontSize: "13px", fontWeight: "bold" },
  error: { fontSize: "12px", color: "#f87171", marginTop: "4px" },
};