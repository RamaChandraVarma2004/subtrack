
import { useEffect, useState } from "react";
import { apiRequest, loginUser, registerUser } from "./api";

const cycleLabels = {
  monthly: "Monthly",
  quarterly: "Quarterly",
  half_yearly: "Half Yearly",
  yearly: "Yearly",
};

const emptyForm = {
  name: "",
  amount: "",
  billing_cycle: "monthly",
  start_date: new Date().toISOString().slice(0, 10),
  next_billing_date: "",
};

function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token"));
  const [user, setUser] = useState(
    JSON.parse(sessionStorage.getItem("user") || "null")
  );

  const [subscriptions, setSubscriptions] = useState([]);
  const [renewals, setRenewals] = useState([]);
  const [summary, setSummary] = useState({
    monthly_spending: "0.00",
    yearly_spending: "0.00",
  });

  const [view, setView] = useState("dashboard");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [authMode, setAuthMode] = useState("login");
  const [authForm, setAuthForm] = useState({
    username: "",
    email: "",
    password: "",
  });

  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");

  async function loadDashboard() {
    if (!token) return;

    setLoading(true);
    setError("");

    try {
      const [subscriptionData, summaryData] = await Promise.all([
        apiRequest("/subscriptions/", {}, token),
        apiRequest("/subscriptions/summary", {}, token),
      ]);

      setSubscriptions(subscriptionData);
      setSummary(summaryData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadRenewals() {
    setLoading(true);
    setError("");

    try {
      const data = await apiRequest(
        "/subscriptions/reminders",
        {},
        token
      );
      setRenewals(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (token) loadDashboard();
  }, [token]);

  function navigate(destination) {
    setView(destination);
    setSearch("");
    setFilter("All");

    if (destination === "renewals") {
      loadRenewals();
    }

    if (destination === "dashboard") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else {
      setTimeout(() => {
        document.querySelector(".table-card")?.scrollIntoView({
          behavior: "smooth",
        });
      }, 100);
    }
  }

  async function handleAuth(e) {
    e.preventDefault();
    setError("");

    try {
      let result;

      if (authMode === "register") {
        await registerUser(
          authForm.username,
          authForm.email,
          authForm.password
        );

        result = await loginUser(
          authForm.email,
          authForm.password
        );
      } else {
        result = await loginUser(
          authForm.email,
          authForm.password
        );
      }

      sessionStorage.setItem("token", result.access_token);
      sessionStorage.setItem("user", JSON.stringify(result.user));

      setToken(result.access_token);
      setUser(result.user);
    } catch (err) {
      setError(err.message);
    }
  }

  function logout() {
    sessionStorage.removeItem("token");
    sessionStorage.removeItem("user");

    setToken(null);
    setUser(null);
    setSubscriptions([]);
    setRenewals([]);
    setSummary({
      monthly_spending: "0.00",
      yearly_spending: "0.00",
    });
  }

  function openAddForm() {
    setEditingId(null);
    setForm(emptyForm);
    setShowForm(true);
  }

  function openEditForm(subscription) {
    setEditingId(subscription.id);

    setForm({
      name: subscription.name,
      amount: subscription.amount,
      billing_cycle: subscription.billing_cycle,
      start_date: subscription.start_date,
      next_billing_date: subscription.next_billing_date || "",
    });

    setShowForm(true);
  }

  async function saveSubscription(e) {
    e.preventDefault();
    setError("");

    const payload = {
      name: form.name,
      amount: Number(form.amount),
      billing_cycle: form.billing_cycle,
      currency: "INR",
      start_date: form.start_date,
      next_billing_date: form.next_billing_date || null,
    };

    try {
      if (editingId) {
        await apiRequest(
          `/subscriptions/${editingId}`,
          {
            method: "PATCH",
            body: JSON.stringify(payload),
          },
          token
        );
      } else {
        await apiRequest(
          "/subscriptions/",
          {
            method: "POST",
            body: JSON.stringify(payload),
          },
          token
        );
      }

      setShowForm(false);
      await loadDashboard();

      if (view === "renewals") await loadRenewals();
    } catch (err) {
      setError(err.message);
    }
  }

  async function toggleStatus(subscription) {
    const newStatus =
      subscription.status === "active" ? "cancelled" : "active";

    try {
      await apiRequest(
        `/subscriptions/${subscription.id}/status`,
        {
          method: "PATCH",
          body: JSON.stringify({ status: newStatus }),
        },
        token
      );

      await loadDashboard();

      if (view === "renewals") await loadRenewals();
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteSubscription(id) {
    if (!window.confirm("Delete this subscription permanently?")) return;

    try {
      await apiRequest(
        `/subscriptions/${id}`,
        { method: "DELETE" },
        token
      );

      await loadDashboard();

      if (view === "renewals") await loadRenewals();
    } catch (err) {
      setError(err.message);
    }
  }

  const active = subscriptions.filter(
    (s) => s.status === "active"
  );

  const displayedSubscriptions = (
    view === "renewals" ? renewals : subscriptions
  ).filter((s) => {
    const matchesSearch = s.name
      .toLowerCase()
      .includes(search.toLowerCase());

    const matchesFilter =
      filter === "All" || s.status === filter.toLowerCase();

    return matchesSearch && matchesFilter;
  });

  if (!token) {
    return (
      <div className="auth-page">
        <form className="auth-card" onSubmit={handleAuth}>
          <div className="auth-brand">◈ SubTrack</div>

          <h1>
            {authMode === "login"
              ? "Welcome back"
              : "Create your account"}
          </h1>

          <p>
            {authMode === "login"
              ? "Sign in to manage your subscriptions."
              : "Get started with your subscription dashboard."}
          </p>

          {error && <div className="error-message">{error}</div>}

          {authMode === "register" && (
            <>
              <label>Username</label>
              <input
                required
                minLength="3"
                value={authForm.username}
                onChange={(e) =>
                  setAuthForm({
                    ...authForm,
                    username: e.target.value,
                  })
                }
                placeholder="Your username"
              />
            </>
          )}

          <label>Email address</label>
          <input
            required
            type="email"
            value={authForm.email}
            onChange={(e) =>
              setAuthForm({
                ...authForm,
                email: e.target.value,
              })
            }
            placeholder="you@example.com"
          />

          <label>Password</label>
          <input
            required
            type="password"
            value={authForm.password}
            onChange={(e) =>
              setAuthForm({
                ...authForm,
                password: e.target.value,
              })
            }
            placeholder="Enter your password"
          />

          <button className="primary-btn auth-submit" type="submit">
            {authMode === "login" ? "Sign in" : "Create account"}
          </button>

          <div className="auth-switch">
            {authMode === "login"
              ? "Don't have an account?"
              : "Already have an account?"}

            <button
              type="button"
              onClick={() => {
                setError("");
                setAuthMode(
                  authMode === "login" ? "register" : "login"
                );
              }}
            >
              {authMode === "login"
                ? "Create account"
                : "Sign in"}
            </button>
          </div>
        </form>
      </div>
    );
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand"><span>◈</span> SubTrack</div>

        <p className="nav-label">WORKSPACE</p>

        <div
          className={`nav-link ${view === "dashboard" ? "selected" : ""}`}
          onClick={() => navigate("dashboard")}
        >
          ▦ <span>Dashboard</span>
        </div>

        <div
          className={`nav-link ${view === "subscriptions" ? "selected" : ""}`}
          onClick={() => navigate("subscriptions")}
        >
          ▤ <span>Subscriptions</span>
        </div>

        <div
          className={`nav-link ${view === "renewals" ? "selected" : ""}`}
          onClick={() => navigate("renewals")}
        >
          ◷ <span>Renewals</span>
        </div>

        <div className="sidebar-footer">
          <div className="avatar">
            {user?.username?.charAt(0).toUpperCase() || "U"}
          </div>

          <div className="user-info">
            <strong>{user?.username || "User"}</strong>
            <small>{user?.email || "Personal account"}</small>
          </div>

          <button className="logout-btn" onClick={logout}>
            ↪
          </button>
        </div>
      </aside>

      <main className="content">
        <header className="page-header">
          <div>
            <p className="eyebrow">OVERVIEW</p>

            <h1>
              {view === "renewals"
                ? "Upcoming renewals"
                : view === "subscriptions"
                ? "Subscriptions"
                : "Dashboard"}
            </h1>

            <p className="subtitle">
              {view === "renewals"
                ? "Subscriptions due within the next 7 days."
                : "Keep track of your recurring expenses."}
            </p>
          </div>

          <button className="primary-btn" onClick={openAddForm}>
            + Add subscription
          </button>
        </header>

        {error && <div className="error-message">{error}</div>}

        {view === "dashboard" && (
          <section className="stats">
            <div className="stat-card">
              <div className="stat-top">
                <span>Monthly spending</span>
                <span className="stat-icon blue">₹</span>
              </div>
              <h2>
                ₹{Number(summary.monthly_spending).toFixed(2)}
              </h2>
              <small>Estimated monthly cost</small>
            </div>

            <div className="stat-card">
              <div className="stat-top">
                <span>Yearly spending</span>
                <span className="stat-icon purple">↗</span>
              </div>
              <h2>
                ₹{Number(summary.yearly_spending).toFixed(2)}
              </h2>
              <small>Estimated yearly cost</small>
            </div>

            <div className="stat-card">
              <div className="stat-top">
                <span>Active subscriptions</span>
                <span className="stat-icon green">✓</span>
              </div>
              <h2>{active.length}</h2>
              <small>Currently active plans</small>
            </div>
          </section>
        )}

        <section className="table-card">
          <div className="table-heading">
            <div>
              <h2>
                {view === "renewals"
                  ? "Subscriptions due soon"
                  : "Your subscriptions"}
              </h2>
              <p>
                {view === "renewals"
                  ? "Renewals due today through the next 7 days."
                  : "View and manage your recurring plans."}
              </p>
            </div>

            <span className="count">
              {displayedSubscriptions.length} total
            </span>
          </div>

          <div className="toolbar">
            <input
              type="search"
              placeholder="Search subscriptions..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />

            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            >
              <option>All</option>
              <option>Active</option>
              <option>Cancelled</option>
            </select>
          </div>

          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>SUBSCRIPTION</th>
                  <th>BILLING CYCLE</th>
                  <th>AMOUNT</th>
                  <th>NEXT RENEWAL</th>
                  <th>STATUS</th>
                  <th>ACTIONS</th>
                </tr>
              </thead>

              <tbody>
                {displayedSubscriptions.map((s) => (
                  <tr key={s.id}>
                    <td><strong>{s.name}</strong></td>

                    <td>
                      {cycleLabels[s.billing_cycle] || s.billing_cycle}
                    </td>

                    <td>₹{Number(s.amount).toFixed(2)}</td>

                    <td>{s.next_billing_date || "—"}</td>

                    <td>
                      <span className={`status ${s.status}`}>
                        {s.status}
                      </span>
                    </td>

                    <td>
                      <div className="actions">
                        <button onClick={() => openEditForm(s)}>
                          Edit
                        </button>

                        <button onClick={() => toggleStatus(s)}>
                          {s.status === "active"
                            ? "Cancel"
                            : "Reactivate"}
                        </button>

                        <button
                          className="delete"
                          onClick={() => deleteSubscription(s.id)}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}

                {!loading && displayedSubscriptions.length === 0 && (
                  <tr>
                    <td colSpan="6" className="empty">
                      {view === "renewals"
                        ? "No upcoming renewals in the next 7 days."
                        : "No subscriptions found."}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {loading && (
            <p className="loading-text">Loading subscriptions...</p>
          )}
        </section>
      </main>

      {showForm && (
        <div className="modal-backdrop">
          <form className="modal" onSubmit={saveSubscription}>
            <div className="modal-heading">
              <div>
                <h2>
                  {editingId ? "Edit subscription" : "New subscription"}
                </h2>
                <p>Enter your subscription details.</p>
              </div>

              <button
                type="button"
                className="close-btn"
                onClick={() => setShowForm(false)}
              >
                ×
              </button>
            </div>

            <label>Subscription name</label>
            <input
              required
              maxLength="100"
              placeholder="e.g. Netflix Premium"
              value={form.name}
              onChange={(e) =>
                setForm({ ...form, name: e.target.value })
              }
            />

            <label>Amount (₹)</label>
            <input
              required
              type="number"
              min="0.01"
              step="0.01"
              value={form.amount}
              onChange={(e) =>
                setForm({ ...form, amount: e.target.value })
              }
            />

            <label>Billing cycle</label>
            <select
              value={form.billing_cycle}
              onChange={(e) =>
                setForm({
                  ...form,
                  billing_cycle: e.target.value,
                })
              }
            >
              <option value="monthly">Monthly</option>
              <option value="quarterly">Quarterly</option>
              <option value="half_yearly">Half Yearly</option>
              <option value="yearly">Yearly</option>
            </select>

            <label>Start date</label>
            <input
              required
              type="date"
              value={form.start_date}
              onChange={(e) =>
                setForm({ ...form, start_date: e.target.value })
              }
            />

            <label>Next renewal date</label>
            <input
              type="date"
              value={form.next_billing_date}
              onChange={(e) =>
                setForm({
                  ...form,
                  next_billing_date: e.target.value,
                })
              }
            />

            <div className="modal-actions">
              <button
                type="button"
                className="cancel-btn"
                onClick={() => setShowForm(false)}
              >
                Cancel
              </button>

              <button type="submit" className="primary-btn">
                Save subscription
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}

export default App;
