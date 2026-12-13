export type Role = "student" | "teacher" | "admin";

export type User = {
  id: number;
  firstname: string;
  lastname: string;
  email: string;
  username: string;
  birthdate: string;
  user_type: Role;
};

export type Competition = {
  id: number;
  name: string;
  description: string;
  start_date: string;
  end_date: string;
  prize: boolean;
  user_id: number;
  creator_name: string | null;
};

export type CompetitionInput = {
  name: string;
  description: string;
  start_date: string;
  end_date: string;
  prize: boolean;
};

export type Entry = {
  id: number;
  name: string;
  title: string;
  description: string;
  submission_date: string;
  competition_id: number;
  user_id: number;
  competition_name: string | null;
  author_name: string | null;
};

export type EntryInput = {
  name: string;
  title: string;
  description: string;
  submission_date: string;
  competition_id: number;
};

export type Student = {
  id: number;
  firstname: string;
  lastname: string;
  email: string;
  username: string;
};

export type Course = {
  id: number;
  name: string;
  code: string;
  description: string;
  teacher_id: number;
  teacher_name: string | null;
  student_count: number;
  enrolled: boolean;
  students: Student[];
};

export type CourseInput = {
  name: string;
  code: string;
  description: string;
};

export type Attendance = {
  id: number;
  course_id: number;
  student_id: number;
  day: string;
  status: "present" | "absent";
  marked_by: number;
  student_name: string | null;
  course_name: string | null;
};

export function canTeach(role: Role) {
  return role === "teacher" || role === "admin";
}

export function canSubmit(role: Role) {
  return role === "student" || role === "admin";
}

export function today() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

export function prettyDate(value: string) {
  const [year, month, day] = value.slice(0, 10).split("-").map(Number);
  return new Date(year, month - 1, day).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}
