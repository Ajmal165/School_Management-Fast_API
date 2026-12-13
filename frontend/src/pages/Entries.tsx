import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Banner, Empty, Field } from "../components/ui";
import type { Entry } from "../types";
import { canSubmit, prettyDate } from "../types";

export function EntriesPage() {
  const { user } = useAuth();
  const [rows, setRows] = useState<Entry[]>([]);
  const [editing, setEditing] = useState<Entry | null>(null);
  const [error, setError] = useState<string | null>(null);

  function load() {
    api<Entry[]>("/entry/")
      .then(setRows)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }

  useEffect(load, []);

  async function remove(id: number) {
    if (!window.confirm("Delete this entry?")) return;
    setError(null);
    try {
      await api(`/entry/${id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete");
    }
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!editing) return;
    setError(null);
    try {
      await api(`/entry/${editing.id}`, {
        method: "PUT",
        body: {
          name: editing.name,
          title: editing.title,
          description: editing.description,
          submission_date: editing.submission_date.slice(0, 10),
          competition_id: editing.competition_id,
        },
      });
      setEditing(null);
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save");
    }
  }

  if (!user) return null;

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">Entries</p>
          <h1>{user.user_type === "student" ? "Your submissions" : "Entries you can see"}</h1>
        </div>
      </header>
      <Banner message={error} />
      {editing && canSubmit(user.user_type) && (
        <form className="card form-card" onSubmit={save}>
          <h2>Edit entry</h2>
          <Field label="Name">
            <input
              value={editing.name}
              onChange={(event) => setEditing({ ...editing, name: event.target.value })}
              required
            />
          </Field>
          <Field label="Title">
            <input
              value={editing.title}
              onChange={(event) => setEditing({ ...editing, title: event.target.value })}
              required
            />
          </Field>
          <Field label="Description">
            <textarea
              value={editing.description}
              onChange={(event) => setEditing({ ...editing, description: event.target.value })}
              required
            />
          </Field>
          <Field label="Submission date">
            <input
              type="date"
              value={editing.submission_date.slice(0, 10)}
              onChange={(event) => setEditing({ ...editing, submission_date: event.target.value })}
              required
            />
          </Field>
          <div className="button-row">
            <button className="primary" type="submit">
              Save
            </button>
            <button className="ghost" type="button" onClick={() => setEditing(null)}>
              Cancel
            </button>
          </div>
        </form>
      )}
      {rows.length === 0 && !error ? (
        <Empty title="No entries" text="Submit one from an open competition." />
      ) : (
        <div className="list">
          {rows.map((entry) => {
            const mine = entry.user_id === user.id || user.user_type === "admin";
            return (
              <article key={entry.id} className="card list-card">
                <div>
                  <p className="code">{entry.competition_name || "Competition"}</p>
                  <h2>{entry.title}</h2>
                  <p>{entry.description}</p>
                  <p className="muted">
                    {entry.author_name || entry.name} · {prettyDate(entry.submission_date)}
                  </p>
                </div>
                <div className="button-row">
                  <Link className="ghost button-link" to={`/competitions/${entry.competition_id}`}>
                    Open
                  </Link>
                  {canSubmit(user.user_type) && mine && (
                    <>
                      <button className="ghost" type="button" onClick={() => setEditing(entry)}>
                        Edit
                      </button>
                      <button className="danger" type="button" onClick={() => remove(entry.id)}>
                        Delete
                      </button>
                    </>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
