import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { Banner, Field } from "../components/ui";
import type { Course, CourseInput } from "../types";

export function CourseEditorPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState<CourseInput>({ name: "", code: "", description: "" });
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const saved = await api<Course>("/course/", { method: "POST", body: form });
      navigate(`/courses/${saved.id}`);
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
          <p className="eyebrow">Courses</p>
          <h1>New course</h1>
        </div>
      </header>
      <form className="card form-card" onSubmit={onSubmit}>
        <Banner message={error} />
        <Field label="Name">
          <input
            value={form.name}
            onChange={(event) => setForm({ ...form, name: event.target.value })}
            required
          />
        </Field>
        <Field label="Code">
          <input
            value={form.code}
            onChange={(event) => setForm({ ...form, code: event.target.value })}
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
        <button className="primary" type="submit" disabled={busy}>
          {busy ? "Saving…" : "Create course"}
        </button>
      </form>
    </section>
  );
}
