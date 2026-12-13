import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { Banner, Field } from "../components/ui";
import type { Competition, CompetitionInput } from "../types";
import { today } from "../types";

const blank: CompetitionInput = {
  name: "",
  description: "",
  start_date: today(),
  end_date: today(),
  prize: false,
};

export function CompetitionEditorPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState<CompetitionInput>(blank);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!id) return;
    api<Competition>(`/competition/${id}`)
      .then((item) =>
        setForm({
          name: item.name,
          description: item.description,
          start_date: item.start_date.slice(0, 10),
          end_date: item.end_date.slice(0, 10),
          prize: item.prize,
        }),
      )
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }, [id]);

  function set<K extends keyof CompetitionInput>(key: K, value: CompetitionInput[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const saved = await api<Competition>(id ? `/competition/${id}` : "/competition/", {
        method: id ? "PUT" : "POST",
        body: form,
      });
      navigate(`/competitions/${saved.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="narrow">
      <header className="page-head">
        <div>
          <p className="eyebrow">Competitions</p>
          <h1>{id ? "Edit competition" : "New competition"}</h1>
        </div>
      </header>
      <form className="card form-card" onSubmit={onSubmit}>
        <Banner message={error} />
        <Field label="Name">
          <input value={form.name} onChange={(event) => set("name", event.target.value)} required />
        </Field>
        <Field label="Description">
          <textarea
            value={form.description}
            onChange={(event) => set("description", event.target.value)}
            required
          />
        </Field>
        <div className="split">
          <Field label="Starts">
            <input
              type="date"
              value={form.start_date}
              onChange={(event) => set("start_date", event.target.value)}
              required
            />
          </Field>
          <Field label="Ends">
            <input
              type="date"
              value={form.end_date}
              onChange={(event) => set("end_date", event.target.value)}
              required
            />
          </Field>
        </div>
        <label className="check">
          <input
            type="checkbox"
            checked={form.prize}
            onChange={(event) => set("prize", event.target.checked)}
          />
          This competition has a prize
        </label>
        <button className="primary" type="submit" disabled={busy}>
          {busy ? "Saving…" : "Save competition"}
        </button>
      </form>
    </section>
  );
}
