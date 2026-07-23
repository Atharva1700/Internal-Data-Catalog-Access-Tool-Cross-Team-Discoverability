import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";
import QueryInterface from "./QueryInterface.jsx";

export default function DatasetDetail() {
  const { name } = useParams();
  const [dataset, setDataset] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getDataset(name).then(setDataset).catch((e) => setError(e.message));
  }, [name]);

  if (error) return <p className="error">{error}</p>;
  if (!dataset) return <p className="muted">Loading...</p>;

  return (
    <div>
      <h2>{dataset.name}</h2>
      <p className="muted">{dataset.description}</p>
      <p>
        Owner: {dataset.owner_team}
        {dataset.owner_contact && ` · ${dataset.owner_contact}`}
      </p>

      <h3>Columns</h3>
      <table>
        <thead>
          <tr>
            <th>Column</th>
            <th>Type</th>
            <th>Description</th>
            <th>PII</th>
          </tr>
        </thead>
        <tbody>
          {dataset.columns.map((c) => (
            <tr key={c.column_name}>
              <td>{c.column_name}</td>
              <td>{c.data_type}</td>
              <td>{c.description}</td>
              <td>{c.is_pii ? "Yes" : ""}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3>Query this dataset</h3>
      <QueryInterface dataset={dataset} />
    </div>
  );
}
