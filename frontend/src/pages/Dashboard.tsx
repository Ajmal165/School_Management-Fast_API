import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import type { Competition, Course, Entry } from "../types";
import { prettyDate } from "../types";

export function DashboardPage() {
  const { user } = useAuth();
  const [competitions, setCompetitions] = useState<Competition[]>([]);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      api<Competition[]>("/competition/"),
      api<Entry[]>("/entry/"),
      api<Course[]>("/course/"),
    ])
      .then(([nextCompetitions, nextEntries, nextCourses]) => {
        setCompetitions(nextCompetitions);
        setEntries(nextEntries);
        setCourses(nextCourses);
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Could not load the desk");
      });
  }, []);

  if (!user) return null;

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">Today</p>
          <h1>
            Good day, {user.firstname}.
          </h1>
        </div>
      </header>
      {error && <p className="banner">{error}</p>}
      <div className="stats">
        <article>
          <span>Competitions</span>
          <strong>{competitions.length}</strong>
        </article>
        <article>
          <span>Visible entries</span>
          <strong>{entries.length}</strong>
        </article>
        <article>
          <span>Courses</span>
          <strong>{courses.length}</strong>
        </article>
      </div>
      <div className="two-col">
        <section className="card">
          <div className="card-head">
            <h2>Open competitions</h2>
            <Link to="/competitions">View all</Link>
          </div>
          {competitions.slice(0, 4).map((item) => (
            <Link key={item.id} className="row-link" to={`/competitions/${item.id}`}>
              <strong>{item.name}</strong>
              <span>
                {prettyDate(item.start_date)} – {prettyDate(item.end_date)}
              </span>
            </Link>
          ))}
          {competitions.length === 0 && <p className="muted">No competitions yet.</p>}
        </section>
        <section className="card">
          <div className="card-head">
            <h2>Courses</h2>
            <Link to="/courses">View all</Link>
          </div>
          {courses.slice(0, 4).map((item) => (
            <Link key={item.id} className="row-link" to={`/courses/${item.id}`}>
              <strong>
                {item.code} · {item.name}
              </strong>
              <span>{item.teacher_name || "Teacher"}</span>
            </Link>
          ))}
          {courses.length === 0 && <p className="muted">No courses yet.</p>}
        </section>
      </div>
    </section>
  );
}
