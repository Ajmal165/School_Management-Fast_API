import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { RequireAuth, useAuth } from "./auth";
import { Layout } from "./components/Layout";
import { CompetitionDetailPage } from "./pages/CompetitionDetail";
import { CompetitionEditorPage } from "./pages/CompetitionEditor";
import { CompetitionsPage } from "./pages/Competitions";
import { CourseDetailPage } from "./pages/CourseDetail";
import { CourseEditorPage } from "./pages/CourseEditor";
import { CoursesPage } from "./pages/Courses";
import { DashboardPage } from "./pages/Dashboard";
import { EntriesPage } from "./pages/Entries";
import { LoginPage } from "./pages/Login";
import { ProfilePage } from "./pages/Profile";
import { RegisterPage } from "./pages/Register";

function GuestOnly({ children }: { children: ReactNode }) {
  const { user, ready } = useAuth();
  if (!ready) return <p className="page-loading">Opening the desk…</p>;
  if (user) return <Navigate to="/" replace />;
  return children;
}

export function App() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <GuestOnly>
            <LoginPage />
          </GuestOnly>
        }
      />
      <Route
        path="/register"
        element={
          <GuestOnly>
            <RegisterPage />
          </GuestOnly>
        }
      />
      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route path="/" element={<DashboardPage />} />
        <Route path="/competitions" element={<CompetitionsPage />} />
        <Route path="/competitions/new" element={<CompetitionEditorPage />} />
        <Route path="/competitions/:id" element={<CompetitionDetailPage />} />
        <Route path="/competitions/:id/edit" element={<CompetitionEditorPage />} />
        <Route path="/entries" element={<EntriesPage />} />
        <Route path="/courses" element={<CoursesPage />} />
        <Route path="/courses/new" element={<CourseEditorPage />} />
        <Route path="/courses/:id" element={<CourseDetailPage />} />
        <Route path="/profile" element={<ProfilePage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
