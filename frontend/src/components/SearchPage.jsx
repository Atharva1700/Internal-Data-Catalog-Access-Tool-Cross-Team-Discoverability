import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

export default function SearchPage() {
  const [q, setQ] = useState("");
  const [owner, setOwner] = useState("");
  const [results, setResults] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const runSearch = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.searchDatasets(q, owner);
      setResults(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSearch();
  }, []);

  return (
    <div>
      <h2>Data Catalog</h2>
      <p className="muted">
        Search datasets by name, owner team, or column description.
      </p>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input
          placeholder="Search e.g. 'shipping status' or 'customer email'"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && runSearch()}
          style={{ flex: 1 }}
        />
        <input
          placeholder="Owner team"
          value={owner}
          onChange={(e) => setOwner(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && runSearch()}
        />
        <button onClick={runSearch}>Search</button>
      </div>

      {error && <p className="error">{error}</p>}
      {loading && <p className="muted">Loading...</p>}

      {results.map((d) => (
        <div className="card" key={d.id}>
          <Link to={`/datasets/${encodeURIComponent(d.name)}`}>
            <strong>{d.name}</strong>
          </Link>
          <p className="muted">{d.description}</p>
          <p>
            Owner: {d.owner_team}
            {d.owner_contact && ` · ${d.owner_contact}`}
          </p>
          {d.tags.map((t) => (
            <span className="tag" key={t}>{t}</span>
          ))}
        </div>
      ))}
      {!loading && results.length === 0 && <p className="muted">No datasets found.</p>}
    </div>
  );
}
