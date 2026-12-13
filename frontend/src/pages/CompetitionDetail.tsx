import { FormEvent, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Banner, Field } from "../components/ui";
import type { Competition, Entry, EntryInput } from "../types";
import { canSubmit, canTeach, prettyDate, today } from "../types";

export function CompetitionDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [item, setItem] = useState<Competition | null>(null);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState<EntryInput>({
    name: "",
    title: "",
    description: "",
    submission_date: today(),
    competition_id: Number(id),
  });

  function load() {
    if (!id) return;
    Promise.all([api<Competition>(`/competition/${id}`), api<Entry[]>("/entry/")])
      .then(([competition, allEntries]) => {
        setItem(competition);
        setEntries(allEntries.filter((entry) => entry.competition_id === competition.id));
        setForm((current) => ({ ...current, competition_id: competition.id }));
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }

  useEffect(load, [id]);

  if (!user) return null;

  const owns = item && (user.user_type === "admin" || item.user_id === user.id);
  const open =
    item &&
    form.submission_date >= item.start_date.slice(0, 10) &&
    form.submission_date <= item.end_date.slice(0, 10);

  async function remove() {
    if (!item || !window.confirm("Delete this competition and its entries?")) return;
    await api(`/competition/${item.id}`, { method: "DELETE" });
    navigate("/competitions");
  }

  async function submitEntry(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await api("/entry/", { method: "POST", body: form });
      setForm((current) => ({ ...current, name: "", title: "", description: "" }));
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit");
    }
  }

  if (!item) {
    return error ? <p className="banner">{error}</p> : <p className="page-loading">Loading…</p>;
  }

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">{item.prize ? "Prize competition" : "Competition"}</p>
          <h1>{item.name}</h1>
          <p className="lede">{item.description}</p>
          <p className="muted">
            {prettyDate(item.start_date)} – {prettyDate(item.end_date)}
            {item.creator_name ? ` · ${item.creator_name}` : ""}
          </p>
        </div>
        {canTeach(user.user_type) && owns && (
          <div className="button-row">
            <Link className="ghost button-link" to={`/competitions/${item.id}/edit`}>
              Edit
            </Link>
            <button className="danger" type="button" onClick={remove}>
              Delete
            </button>
          </div>
        )}
      </header>
      <Banner message={error} />
      <div className="two-col">
        <section className="card">
          <h2>Entries</h2>
          {entries.length === 0 && <p className="muted">No entries in your view yet.</p>}
          {entries.map((entry) => (
            <article key={entry.id} className="stack-item">
              <strong>{entry.title}</strong>
              <span>
                {entry.author_name || entry.name} · {prettyDate(entry.submission_date)}
              </span>
              <p>{entry.description}</p>
            </article>
          ))}
        </section>
        {canSubmit(user.user_type) && (
          <form className="card form-card" onSubmit={submitEntry}>
            <h2>Submit an entry</h2>
            {!open && (
              <p className="banner">Pick a submission date inside the competition window.</p>
            )}
            <Field label="Name on the work">
              <input
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                required
              />
            </Field>
            <Field label="Title">
              <input
                value={form.title}
                onChange={(event) => setForm({ ...form, title: event.target.value })}
                required
              />
            </Field>
            <Field label="Description">
              <textarea
                value={form.description}
                onChange={(event) => setForm({ ...form, description: event.target.value })}
                required
              />
            </Field>
            <Field label="Submission date">
              <input
                type="date"
                value={form.submission_date}
                onChange={(event) => setForm({ ...form, submission_date: event.target.value })}
                required
              />
            </Field>
            <button className="primary" type="submit" disabled={!open}>
              Submit entry
            </button>
          </form>
        )}
      </div>
    </section>
  );
}
