import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Empty } from "../components/ui";
import type { Competition } from "../types";
import { canTeach, prettyDate } from "../types";

export function CompetitionsPage() {
  const { user } = useAuth();
  const [rows, setRows] = useState<Competition[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Competition[]>("/competition/")
      .then(setRows)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }, []);

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">Competitions</p>
          <h1>What the school is running</h1>
        </div>
        {user && canTeach(user.user_type) && (
          <Link className="primary button-link" to="/competitions/new">
            New competition
          </Link>
        )}
      </header>
      {error && <p className="banner">{error}</p>}
      {rows.length === 0 && !error ? (
        <Empty title="Nothing posted" text="Teachers and admins can open a competition from here." />
      ) : (
        <div className="card-grid">
          {rows.map((item) => (
            <Link key={item.id} className="card lift" to={`/competitions/${item.id}`}>
              <p className="code">{item.prize ? "Prize" : "Open entry"}</p>
              <h2>{item.name}</h2>
              <p>{item.description}</p>
              <p className="muted">
                {prettyDate(item.start_date)} – {prettyDate(item.end_date)}
                {item.creator_name ? ` · ${item.creator_name}` : ""}
              </p>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}
