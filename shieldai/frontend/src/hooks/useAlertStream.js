import { useEffect, useState, useRef } from "react";

export function useAlertStream(wsUrl = "ws://localhost:8000/ws/alerts") {
  const [alerts, setAlerts]       = useState([]);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);

  useEffect(() => {
    function connect() {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;
      ws.onopen    = () => setConnected(true);
      ws.onclose   = () => { setConnected(false); setTimeout(connect, 3000); };
      ws.onmessage = (e) => {
        const data = JSON.parse(e.data);
        if (data.type === "ALERT") setAlerts(prev => [data, ...prev].slice(0, 100));
      };
    }
    connect();
    return () => wsRef.current?.close();
  }, [wsUrl]);

  useEffect(() => {
    const id = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) wsRef.current.send("ping");
    }, 20000);
    return () => clearInterval(id);
  }, []);

  return { alerts, connected };
}
