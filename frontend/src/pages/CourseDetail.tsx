import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Banner, Field } from "../components/ui";
import type { Attendance, Course } from "../types";
import { canTeach, prettyDate, today } from "../types";

export function CourseDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [course, setCourse] = useState<Course | null>(null);
  const [marks, setMarks] = useState<Record<number, "present" | "absent">>({});
  const [history, setHistory] = useState<Attendance[]>([]);
  const [day, setDay] = useState(today());
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState({ name: "", code: "", description: "" });
  const [error, setError] = useState<string | null>(null);

  function load() {
    if (!id) return;
    api<Course>(`/course/${id}`)
      .then((next) => {
        setCourse(next);
        setDraft({ name: next.name, code: next.code, description: next.description });
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }

  useEffect(load, [id]);

  useEffect(() => {
    if (!id || !user) return;
    const path =
      user.user_type === "student"
        ? `/attendance/course/${id}`
        : `/attendance/course/${id}?day=${day}`;
    api<Attendance[]>(path)
      .then((rows) => {
        const next: Record<number, "present" | "absent"> = {};
        rows.forEach((row) => {
          next[row.student_id] = row.status;
        });
        setMarks(next);
        setHistory(rows);
      })
      .catch((err: unknown) =>
        setError(err instanceof Error ? err.message : "Could not load attendance"),
      );
  }, [id, day, user, course?.student_count, course?.enrolled]);

  if (!user) return null;
  if (!course) {
    return error ? <p className="banner">{error}</p> : <p className="page-loading">Loading…</p>;
  }

  const owns = user.user_type === "admin" || course.teacher_id === user.id;

  async function enroll() {
    setError(null);
    try {
      setCourse(await api<Course>(`/course/${course!.id}/enroll`, { method: "POST" }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not enroll");
    }
  }

  async function leave() {
    setError(null);
    try {
      await api(`/course/${course!.id}/enroll`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not leave");
    }
  }

  async function remove() {
    if (!window.confirm("Delete this course, its roster, and attendance?")) return;
    await api(`/course/${course!.id}`, { method: "DELETE" });
    navigate("/courses");
  }

  async function saveCourse(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      setCourse(await api<Course>(`/course/${course!.id}`, { method: "PUT", body: draft }));
      setEditing(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save");
    }
  }

  async function saveAttendance(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await api("/attendance/", {
        method: "POST",
        body: {
          course_id: course!.id,
          day,
          records: course!.students.map((student) => ({
            student_id: student.id,
            status: marks[student.id] ?? "present",
          })),
        },
      });
      const rows = await api<Attendance[]>(`/attendance/course/${course!.id}?day=${day}`);
      setHistory(rows);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save attendance");
    }
  }

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">{course.code}</p>
          <h1>{course.name}</h1>
          <p className="lede">{course.description}</p>
          <p className="muted">
            {course.teacher_name || "Teacher"} · {course.student_count} students
          </p>
        </div>
        <div className="button-row">
          {user.user_type === "student" && !course.enrolled && (
            <button className="primary" type="button" onClick={enroll}>
              Enroll
            </button>
          )}
          {user.user_type === "student" && course.enrolled && (
            <button className="ghost" type="button" onClick={leave}>
              Leave course
            </button>
          )}
          {canTeach(user.user_type) && owns && (
            <>
              <button className="ghost" type="button" onClick={() => setEditing((value) => !value)}>
                Edit
              </button>
              <button className="danger" type="button" onClick={remove}>
                Delete
              </button>
            </>
          )}
        </div>
      </header>
      <Banner message={error} />
      {editing && (
        <form className="card form-card" onSubmit={saveCourse}>
          <Field label="Name">
            <input
              value={draft.name}
              onChange={(event) => setDraft({ ...draft, name: event.target.value })}
              required
            />
          </Field>
          <Field label="Code">
            <input
              value={draft.code}
              onChange={(event) => setDraft({ ...draft, code: event.target.value })}
              required
            />
          </Field>
          <Field label="Description">
            <textarea
              value={draft.description}
              onChange={(event) => setDraft({ ...draft, description: event.target.value })}
              required
            />
          </Field>
          <button className="primary" type="submit">
            Save course
          </button>
        </form>
      )}
      {canTeach(user.user_type) && owns && (
        <form className="card" onSubmit={saveAttendance}>
          <div className="card-head">
            <h2>Attendance</h2>
            <input type="date" value={day} onChange={(event) => setDay(event.target.value)} />
          </div>
          {course.students.length === 0 && <p className="muted">No students enrolled yet.</p>}
          {course.students.map((student) => (
            <label key={student.id} className="roster">
              <span>
                {student.firstname} {student.lastname}
                <small>{student.email}</small>
              </span>
              <select
                value={marks[student.id] ?? "present"}
                onChange={(event) =>
                  setMarks({
                    ...marks,
                    [student.id]: event.target.value as "present" | "absent",
                  })
                }
              >
                <option value="present">Present</option>
                <option value="absent">Absent</option>
              </select>
            </label>
          ))}
          {course.students.length > 0 && (
            <button className="primary" type="submit">
              Save {prettyDate(day)}
            </button>
          )}
        </form>
      )}
      {user.user_type === "student" && (
        <section className="card">
          <h2>Your attendance</h2>
          {history.length === 0 && <p className="muted">No mark for this date.</p>}
          {history.map((row) => (
            <p key={row.id} className="stack-item">
              <strong>{prettyDate(row.day)}</strong>
              <span>{row.status}</span>
            </p>
          ))}
        </section>
      )}
    </section>
  );
}
