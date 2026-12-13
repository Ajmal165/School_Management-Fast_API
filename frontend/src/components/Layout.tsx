import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth";

const links = [
  { to: "/", label: "Today", end: true },
  { to: "/competitions", label: "Competitions", end: false },
  { to: "/entries", label: "Entries", end: false },
  { to: "/courses", label: "Courses", end: false },
  { to: "/profile", label: "Profile", end: false },
];

export function Layout() {
  const { user, logout } = useAuth();
  if (!user) return null;

  return (
    <div className="shell">
      <aside className="sidebar">
        <p className="brand-kicker">North Hall</p>
        <p className="brand-title">School desk</p>
        <nav>
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} end={link.end}>
              {link.label}
            </NavLink>
          ))}
        </nav>
        <div className="who">
          <strong>
            {user.firstname} {user.lastname}
          </strong>
          <span>{user.user_type}</span>
          <button type="button" className="text-button" onClick={logout}>
            Sign out
          </button>
        </div>
      </aside>
      <main className="stage">
        <Outlet />
      </main>
    </div>
  );
}
