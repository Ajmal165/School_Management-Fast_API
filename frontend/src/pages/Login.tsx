import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Banner, Field } from "../components/ui";
import type { User } from "../types";

export function LoginPage() {
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const result = await api<{ access_token: string; refresh_token: string }>("/user/login", {
        method: "POST",
        auth: false,
        body: { email, password },
      });
      localStorage.setItem("access_token", result.access_token);
      localStorage.setItem("refresh_token", result.refresh_token);
      const me = await api<User>("/user/me");
      setUser(me);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not sign in");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="auth-screen">
      <div className="auth-copy">
        <p className="brand-kicker">North Hall</p>
        <h1>The school desk is open.</h1>
        <p>
          Competitions, courses, and attendance live in one place for students, teachers, and
          admins.
        </p>
      </div>
      <form className="card form-card" onSubmit={onSubmit}>
        <h2>Sign in</h2>
        <Banner message={error} />
        <Field label="Email">
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />
        </Field>
        <Field label="Password">
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />
        </Field>
        <button className="primary" type="submit" disabled={busy}>
          {busy ? "Signing in…" : "Enter"}
        </button>
        <p className="form-note">
          New here? <Link to="/register">Create an account</Link>
        </p>
      </form>
    </section>
  );
}
