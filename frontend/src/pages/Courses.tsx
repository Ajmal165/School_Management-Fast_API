import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Empty } from "../components/ui";
import type { Course } from "../types";
import { canTeach } from "../types";

export function CoursesPage() {
  const { user } = useAuth();
  const [rows, setRows] = useState<Course[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Course[]>("/course/")
      .then(setRows)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Could not load"));
  }, []);

  return (
    <section>
      <header className="page-head">
        <div>
          <p className="eyebrow">Courses</p>
          <h1>Classes on the board</h1>
        </div>
        {user && canTeach(user.user_type) && (
          <Link className="primary button-link" to="/courses/new">
            New course
          </Link>
        )}
      </header>
      {error && <p className="banner">{error}</p>}
      {rows.length === 0 && !error ? (
        <Empty title="No courses" text="Teachers can add a course, then students enroll." />
      ) : (
        <div className="card-grid">
          {rows.map((course) => (
            <Link key={course.id} className="card lift" to={`/courses/${course.id}`}>
              <p className="code">{course.code}</p>
              <h2>{course.name}</h2>
              <p>{course.description}</p>
              <p className="muted">
                {course.teacher_name || "Teacher"} · {course.student_count} students
                {course.enrolled ? " · enrolled" : ""}
              </p>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}
