import React, { useState } from "react";
import { useContacts } from "../hooks/useContacts";

export default function Contacts() {
  const { contacts, loading, addContact, updateContact, deleteContact, testSMS } = useContacts();
  const [form, setForm] = useState({ name:"", phone_number:"", role:"Security Staff", alert_level:"all" });
  const [error, setError] = useState("");

  const handleAdd = async () => {
    setError("");
    try {
      await addContact(form);
      setForm({ name:"", phone_number:"", role:"Security Staff", alert_level:"all" });
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div className="p-6 max-w-2xl">
      <h1 className="text-xl font-semibold mb-6">Emergency Contacts</h1>

      {/* Add form */}
      <div className="bg-gray-800 rounded-lg p-4 mb-6">
        <h2 className="text-sm text-gray-400 uppercase tracking-wider mb-4">Add Contact</h2>
        <div className="grid grid-cols-2 gap-3 mb-3">
          <input className="bg-gray-700 rounded px-3 py-2 text-sm" placeholder="Full name"
            value={form.name} onChange={e => setForm({...form, name: e.target.value})} />
          <input className="bg-gray-700 rounded px-3 py-2 text-sm" placeholder="+91 98765 43210"
            value={form.phone_number} onChange={e => setForm({...form, phone_number: e.target.value})} />
          <select className="bg-gray-700 rounded px-3 py-2 text-sm"
            value={form.role} onChange={e => setForm({...form, role: e.target.value})}>
            {["Security Staff","Store Manager","Loss Prevention","Owner"].map(r => <option key={r}>{r}</option>)}
          </select>
          <select className="bg-gray-700 rounded px-3 py-2 text-sm"
            value={form.alert_level} onChange={e => setForm({...form, alert_level: e.target.value})}>
            <option value="all">All alerts (&gt;85%)</option>
            <option value="critical">Critical only (&gt;95%)</option>
            <option value="none">Paused</option>
          </select>
        </div>
        {error && <p className="text-red-400 text-xs mb-2">{error}</p>}
        <button onClick={handleAdd} className="bg-white text-gray-900 text-sm px-4 py-2 rounded font-medium">Add Contact</button>
      </div>

      {/* Contact list */}
      <div className="space-y-2">
        {loading && <p className="text-gray-400 text-sm">Loading…</p>}
        {contacts.map(c => (
          <div key={c.id} className={`bg-gray-800 border border-gray-700 rounded-lg p-3 flex items-center gap-3 ${!c.active ? "opacity-50" : ""}`}>
            <div className="flex-1">
              <p className="text-sm font-medium">{c.name}</p>
              <p className="text-xs text-gray-400 font-mono">{c.phone_number} · {c.role}</p>
            </div>
            <span className="text-xs px-2 py-0.5 rounded bg-gray-700 text-gray-300">{c.alert_level}</span>
            <button onClick={() => testSMS(c.id)} className="text-xs border border-gray-600 px-2 py-1 rounded hover:bg-gray-700">Test SMS</button>
            <button onClick={() => updateContact(c.id, { active: !c.active })}
              className={`text-xs px-2 py-1 rounded ${c.active ? "bg-green-900 text-green-300" : "bg-gray-700 text-gray-400"}`}>
              {c.active ? "Active" : "Paused"}
            </button>
            <button onClick={() => deleteContact(c.id)} className="text-xs text-red-400 hover:text-red-300">Remove</button>
          </div>
        ))}
      </div>
    </div>
  );
}
