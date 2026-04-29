import { useState, useEffect, useCallback } from "react";
const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

export function useIncidents() {
  const [incidents, setIncidents] = useState([]);
  const [stats, setStats]         = useState({});
  const [loading, setLoading]     = useState(false);

  const fetchIncidents = useCallback(async () => {
    setLoading(true);
    const [inc, st] = await Promise.all([
      fetch(`${API}/incidents/?limit=100`).then(r => r.json()),
      fetch(`${API}/incidents/stats`).then(r => r.json()),
    ]);
    setIncidents(inc); setStats(st); setLoading(false);
  }, []);

  const resolveIncident = async (id) => { await fetch(`${API}/incidents/${id}/resolve`, { method:"PATCH" }); await fetchIncidents(); };

  useEffect(() => { fetchIncidents(); }, [fetchIncidents]);
  return { incidents, stats, loading, resolveIncident, refresh: fetchIncidents };
}
