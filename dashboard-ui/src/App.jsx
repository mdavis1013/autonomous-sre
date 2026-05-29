import { useState, useEffect } from "react";
import ServiceCard from "./components/ServiceCard";
import EventFeed from "./components/EventFeed";
import IncidentList from "./components/IncidentList";
import FailureChart from "./components/FailureChart";

const API = "http://localhost:8080";

export default function App() {
  const [stats, setStats] = useState([]);
  const [events, setEvents] = useState([]);
  const [incidents, setIncidents] = useState([]);

  useEffect(() => {
    const fetchAll = async () => {
      const [s, e, i] = await Promise.all([
        fetch(`${API}/stats`).then(r => r.json()),
        fetch(`${API}/events`).then(r => r.json()),
        fetch(`${API}/incidents`).then(r => r.json()),
      ]);
      setStats(s);
      setEvents(e);
      setIncidents(i);
    };

    fetchAll();
    const interval = setInterval(fetchAll, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <h1 style={styles.title}>🛰️ Autonomous SRE Dashboard</h1>
        <span style={styles.live}>● LIVE</span>
      </header>

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Service Health</h2>
        <div style={styles.cardRow}>
          {stats.map(s => <ServiceCard key={s.service} data={s} />)}
        </div>
      </section>

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Failure Overview</h2>
        <FailureChart stats={stats} />
      </section>

      <div style={styles.twoCol}>
        <section style={styles.section}>
          <h2 style={styles.sectionTitle}>Live Event Feed</h2>
          <EventFeed events={events} />
        </section>

        <section style={styles.section}>
          <h2 style={styles.sectionTitle}>Incident Reports</h2>
          <IncidentList incidents={incidents} />
        </section>
      </div>
    </div>
  );
}

const styles = {
  app: { background: "#0f1117", minHeight: "100vh", color: "#e2e8f0", fontFamily: "monospace", padding: "24px" },
  header: { display: "flex", alignItems: "center", gap: "16px", marginBottom: "32px" },
  title: { fontSize: "24px", fontWeight: "bold", color: "#fff", margin: 0 },
  live: { color: "#22c55e", fontSize: "14px", animation: "pulse 2s infinite" },
  section: { marginBottom: "32px" },
  sectionTitle: { fontSize: "14px", color: "#94a3b8", textTransform: "uppercase", letterSpacing: "2px", marginBottom: "12px" },
  cardRow: { display: "flex", gap: "16px", flexWrap: "wrap" },
  twoCol: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "24px" },
};