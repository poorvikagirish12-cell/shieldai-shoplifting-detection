import { useState, useEffect, useCallback } from "react";
const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

export function useContacts() {
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading]   = useState(false);

  const fetchContacts = useCallback(async () => {
    setLoading(true);
    const res = await fetch(`${API}/contacts/`);
    setContacts(await res.json());
    setLoading(false);
  }, []);

  const addContact    = async (p) => { await fetch(`${API}/contacts/`, { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(p) }); await fetchContacts(); };
  const updateContact = async (id, p) => { await fetch(`${API}/contacts/${id}`, { method:"PATCH", headers:{"Content-Type":"application/json"}, body:JSON.stringify(p) }); await fetchContacts(); };
  const deleteContact = async (id) => { await fetch(`${API}/contacts/${id}`, { method:"DELETE" }); await fetchContacts(); };
  const testSMS       = async (id) => (await fetch(`${API}/contacts/${id}/test-sms`, { method:"POST" })).json();

  useEffect(() => { fetchContacts(); }, [fetchContacts]);
  return { contacts, loading, addContact, updateContact, deleteContact, testSMS };
}
