import React from "react";
import { useAlertStream } from "../hooks/useAlertStream";
import { useIncidents } from "../hooks/useIncidents";

const BEHAVIOR_COLOR = {
  concealment: "#ef4444",
  rapid_sweep: "#f59e0b",
  bag_stuffing: "#f97316",
  label_removal: "#a855f7",
};

export default function Dashboard() {
  const { alerts, connected } = useAlertStream();
  const { incidents, stats }  = useIncidents();

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold">Live Monitor</h1>
        <span className={`text-xs px-2 py-1 rounded ${connected ? "bg-green-900 text-green-300" : "bg-red-900 text-red-300"}`}>
          {connected ? "● WebSocket connected" : "○ Reconnecting…"}
        </span>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-8">
        {[
          { label: "Incidents today", value: stats.total ?? "—" },
          { label: "Unresolved",      value: stats.unresolved ?? "—" },
          { label: "SMS sent",        value: stats.sms_sent ?? "—" },
          { label: "Live alerts",     value: alerts.length },
        ].map(({ label, value }) => (
          <div key={label} className="bg-gray-800 rounded-lg p-4">
            <p className="text-xs text-gray-400 mb-1">{label}</p>
            <p className="text-2xl font-semibold">{value}</p>
          </div>
        ))}
      </div>

      {/* Recent live alerts feed */}
      <h2 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-3">Live Alerts</h2>
      <div className="space-y-2">
        {alerts.length === 0 && (
          <p className="text-gray-500 text-sm">No alerts yet — system is monitoring.</p>
        )}
        {alerts.map((a, i) => (
          <div key={i} className="bg-gray-800 border border-gray-700 rounded-lg p-3 flex items-center gap-4">
            <span className="w-2 h-2 rounded-full flex-shrink-0" style={{ background: BEHAVIOR_COLOR[a.behavior] ?? "#fff" }} />
            <span className="font-mono text-xs text-gray-400">{a.timestamp}</span>
            <span className="text-sm flex-1">{a.camera_id}</span>
            <span className="text-xs px-2 py-0.5 rounded" style={{ background: BEHAVIOR_COLOR[a.behavior] + "33", color: BEHAVIOR_COLOR[a.behavior] }}>
              {a.behavior}
            </span>
            <span className="text-xs text-gray-400">{(a.confidence * 100).toFixed(0)}%</span>
            {a.sms_sent && <span className="text-xs text-green-400">SMS ✓</span>}
          </div>
        ))}
      </div>
    </div>
  );
}
