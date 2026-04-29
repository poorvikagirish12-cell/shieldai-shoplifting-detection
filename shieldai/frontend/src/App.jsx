import React, { useState } from "react";
import Dashboard   from "./pages/Dashboard";
import Contacts    from "./pages/Contacts";
import IncidentLog from "./pages/IncidentLog";

const NAV = [
  { id: "dashboard",  label: "Live Monitor",   icon: "▦" },
  { id: "incidents",  label: "Incident Log",   icon: "◈" },
  { id: "contacts",   label: "Contacts",        icon: "☏" },
];

export default function App() {
  const [page, setPage] = useState("dashboard");

  return (
    <div className="min-h-screen bg-gray-900 text-white flex">
      {/* Sidebar */}
      <aside className="w-48 bg-gray-900 border-r border-gray-800 flex flex-col py-4">
        <div className="px-4 pb-4 border-b border-gray-800 mb-2">
          <p className="text-sm font-medium">ShieldAI</p>
          <p className="text-xs text-gray-500">Detection v2.1</p>
        </div>
        {NAV.map(n => (
          <button key={n.id} onClick={() => setPage(n.id)}
            className={`flex items-center gap-2 px-4 py-2 text-sm text-left transition-colors ${page === n.id ? "bg-gray-800 text-white font-medium" : "text-gray-400 hover:text-white hover:bg-gray-800"}`}>
            <span className="w-4 text-center">{n.icon}</span>{n.label}
          </button>
        ))}
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        {page === "dashboard"  && <Dashboard />}
        {page === "incidents"  && <IncidentLog />}
        {page === "contacts"   && <Contacts />}
      </main>
    </div>
  );
}
