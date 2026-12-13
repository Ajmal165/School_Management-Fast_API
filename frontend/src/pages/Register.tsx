import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { Banner, Field } from "../components/ui";
import type { Role } from "../types";

export function RegisterPage() {
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({
    firstname: "",
    lastname: "",
    username: "",
    email: "",
    password: "",
    birthdate: "",
    user_type: "student" as Role,
  });

  function set<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/user/register", { method: "POST", auth: false, body: form });
      navigate("/login");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not register");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="auth-screen">
      <div className="auth-copy">
        <p className="brand-kicker">North Hall</p>
        <h1>Take a seat.</h1>
        <p>Choose the role that matches how you use the school. You can sign in right after.</p>
      </div>
      <form className="card form-card" onSubmit={onSubmit}>
        <h2>Create account</h2>
        <Banner message={error} />
        <div className="split">
          <Field label="First name">
            <input
              value={form.firstname}
              onChange={(event) => set("firstname", event.target.value)}
              required
            />
          </Field>
          <Field label="Last name">
            <input
              value={form.lastname}
              onChange={(event) => set("lastname", event.target.value)}
              required
            />
          </Field>
        </div>
        <Field label="Username">
          <input
            value={form.username}
            onChange={(event) => set("username", event.target.value)}
            required
          />
        </Field>
        <Field label="Email">
          <input
            type="email"
            value={form.email}
            onChange={(event) => set("email", event.target.value)}
            required
          />
        </Field>
        <Field label="Password">
          <input
            type="password"
            value={form.password}
            onChange={(event) => set("password", event.target.value)}
            minLength={8}
            required
          />
        </Field>
        <div className="split">
          <Field label="Birth date">
            <input
              type="date"
              value={form.birthdate}
              onChange={(event) => set("birthdate", event.target.value)}
              required
            />
          </Field>
          <Field label="Role">
            <select
              value={form.user_type}
              onChange={(event) => set("user_type", event.target.value as Role)}
            >
              <option value="student">Student</option>
              <option value="teacher">Teacher</option>
              <option value="admin">Admin</option>
            </select>
          </Field>
        </div>
        <button className="primary" type="submit" disabled={busy}>
          {busy ? "Creating…" : "Create account"}
        </button>
        <p className="form-note">
          Already registered? <Link to="/login">Sign in</Link>
        </p>
      </form>
    </section>
  );
}
