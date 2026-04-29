import React from "react";
import { useIncidents } from "../hooks/useIncidents";

const BEHAVIOR_COLOR = {
  concealment: "#ef4444",
  rapid_sweep: "#f59e0b",
  bag_stuffing: "#f97316",
  label_removal: "#a855f7",
};

export default function IncidentLog() {
  const { incidents, stats, loading, resolveIncident, refresh } = useIncidents();

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold">Incident Log</h1>
        <button onClick={refresh} className="text-xs border border-gray-600 px-3 py-1.5 rounded hover:bg-gray-800">Refresh</button>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-gray-800 rounded-lg p-4"><p className="text-xs text-gray-400 mb-1">Total incidents</p><p className="text-2xl font-semibold">{stats.total ?? 0}</p></div>
        <div className="bg-gray-800 rounded-lg p-4"><p className="text-xs text-gray-400 mb-1">Unresolved</p><p className="text-2xl font-semibold text-red-400">{stats.unresolved ?? 0}</p></div>
        <div className="bg-gray-800 rounded-lg p-4"><p className="text-xs text-gray-400 mb-1">SMS alerts sent</p><p className="text-2xl font-semibold text-green-400">{stats.sms_sent ?? 0}</p></div>
      </div>

      {loading && <p className="text-gray-400 text-sm">Loading…</p>}

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-xs text-gray-400 uppercase tracking-wider border-b border-gray-700">
              <th className="pb-2 pr-4">Time</th>
              <th className="pb-2 pr-4">Camera</th>
              <th className="pb-2 pr-4">Behavior</th>
              <th className="pb-2 pr-4">Confidence</th>
              <th className="pb-2 pr-4">SMS</th>
              <th className="pb-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {incidents.map(inc => (
              <tr key={inc.id} className="border-b border-gray-800 hover:bg-gray-800/50">
                <td className="py-2 pr-4 font-mono text-xs text-gray-400">{new Date(inc.timestamp).toLocaleTimeString()}</td>
                <td className="py-2 pr-4">{inc.camera_id}</td>
                <td className="py-2 pr-4">
                  <span className="text-xs px-2 py-0.5 rounded" style={{ background: (BEHAVIOR_COLOR[inc.behavior] ?? "#999") + "33", color: BEHAVIOR_COLOR[inc.behavior] ?? "#999" }}>
                    {inc.behavior}
                  </span>
                </td>
                <td className="py-2 pr-4 text-xs">{(inc.confidence * 100).toFixed(0)}%</td>
                <td className="py-2 pr-4 text-xs">{inc.sms_sent_to ? <span className="text-green-400">Sent</span> : <span className="text-gray-500">—</span>}</td>
                <td className="py-2">
                  {inc.resolved
                    ? <span className="text-xs text-gray-500">Resolved</span>
                    : <button onClick={() => resolveIncident(inc.id)} className="text-xs border border-gray-600 px-2 py-0.5 rounded hover:bg-gray-700">Resolve</button>
                  }
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
