import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, Cell } from "recharts";

export default function FailureChart({ stats }) {
  const data = stats.map(s => ({
    name: s.service.replace("-service", ""),
    Successes: s.successes,
    Failures: s.failures,
  }));

  return (
    <div style={styles.container}>
      {data.length === 0 ? (
        <p style={styles.empty}>No data yet — trigger some requests!</p>
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
            <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 12 }} />
            <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} />
            <Tooltip
              contentStyle={{ background: "#1e2130", border: "1px solid #334155", borderRadius: "8px", color: "#e2e8f0" }}
            />
            <Legend wrapperStyle={{ color: "#94a3b8", fontSize: 12 }} />
            <Bar dataKey="Successes" fill="#22c55e" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Failures" fill="#ef4444" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

const styles = {
  container: { background: "#1e2130", borderRadius: "12px", padding: "16px" },
  empty: { color: "#64748b", fontSize: "13px", textAlign: "center", padding: "32px 0" },
};