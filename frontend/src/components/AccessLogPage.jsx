import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function AccessLogPage() {
  const [entries, setEntries] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getAccessLog({ limit: 200 }).then(setEntries).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error">{error}</p>;

  return (
    <div>
      <h2>Access Log</h2>
      <p className="muted">Who accessed what dataset, and when.</p>
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>User</th>
            <th>Dataset</th>
            <th>Action</th>
            <th>Rows</th>
          </tr>
        </thead>
        <tbody>
          {entries.map((e) => (
            <tr key={e.id}>
              <td>{new Date(e.created_at).toLocaleString()}</td>
              <td>{e.user_email}</td>
              <td>{e.dataset_name}</td>
              <td>{e.action}</td>
              <td>{e.row_count ?? "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
