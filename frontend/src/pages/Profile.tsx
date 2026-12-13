import { useAuth } from "../auth";
import { prettyDate } from "../types";

export function ProfilePage() {
  const { user } = useAuth();
  if (!user) return null;

  return (
    <section className="narrow">
      <header className="page-head">
        <div>
          <p className="eyebrow">Profile</p>
          <h1>
            {user.firstname} {user.lastname}
          </h1>
        </div>
      </header>
      <dl className="card facts">
        <div>
          <dt>Role</dt>
          <dd>{user.user_type}</dd>
        </div>
        <div>
          <dt>Username</dt>
          <dd>{user.username}</dd>
        </div>
        <div>
          <dt>Email</dt>
          <dd>{user.email}</dd>
        </div>
        <div>
          <dt>Birth date</dt>
          <dd>{prettyDate(user.birthdate)}</dd>
        </div>
      </dl>
    </section>
  );
}
