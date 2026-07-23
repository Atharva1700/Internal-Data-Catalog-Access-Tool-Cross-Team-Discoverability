import React, { useState } from "react";
import { api } from "../api.js";

const OPS = ["=", "!=", ">", "<", ">=", "<=", "like"];

export default function QueryInterface({ dataset }) {
  const [filters, setFilters] = useState([{ column: "", op: "=", value: "" }]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const columnNames = dataset.columns.map((c) => c.column_name);

  const updateFilter = (i, field, value) => {
    const next = [...filters];
    next[i] = { ...next[i], [field]: value };
    setFilters(next);
  };

  const addFilter = () => setFilters([...filters, { column: "", op: "=", value: "" }]);
  const removeFilter = (i) => setFilters(filters.filter((_, idx) => idx !== i));

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      const activeFilters = filters.filter((f) => f.column && f.value !== "");
      const data = await api.runQuery(dataset.name, { filters: activeFilters, limit: 100 });
      setResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <p className="muted">
        Build filters below — no SQL needed. Only documented, non-restricted columns can be queried.
      </p>
      {filters.map((f, i) => (
        <div key={i} style={{ display: "flex", gap: 8, marginBottom: 8 }}>
          <select value={f.column} onChange={(e) => updateFilter(i, "column", e.target.value)}>
            <option value="">Column...</option>
            {columnNames.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <select value={f.op} onChange={(e) => updateFilter(i, "op", e.target.value)}>
            {OPS.map((op) => <option key={op} value={op}>{op}</option>)}
          </select>
          <input
            placeholder="value"
            value={f.value}
            onChange={(e) => updateFilter(i, "value", e.target.value)}
          />
          <button className="secondary" onClick={() => removeFilter(i)}>Remove</button>
        </div>
      ))}
      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <button className="secondary" onClick={addFilter}>+ Add filter</button>
        <button onClick={run} disabled={loading}>{loading ? "Running..." : "Run query"}</button>
      </div>

      {error && <p className="error">{error}</p>}

      {result && (
        <div>
          <p className="muted">{result.row_count} row(s)</p>
          <table>
            <thead>
              <tr>{result.columns.map((c) => <th key={c}>{c}</th>)}</tr>
            </thead>
            <tbody>
              {result.rows.map((row, idx) => (
                <tr key={idx}>
                  {result.columns.map((c) => <td key={c}>{String(row[c])}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
