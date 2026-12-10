import { useEffect, useState } from "react";
import { useNavigate } from "react-router";
import { apiClient } from "../api/client";
import { useAuth } from "../hooks/useAuth";

interface ProfileStats {
  total: number;
  inUse: number;
  expiring: number;
}

function formatMemberSince(isoDate: string): string {
  const parsed = new Date(isoDate);
  if (Number.isNaN(parsed.getTime())) {
    return "Miembro de Lux";
  }

  const rawMonth = new Intl.DateTimeFormat("es-AR", { month: "short" })
    .format(parsed)
    .replace(/\.$/, "");
  const capitalizedMonth = rawMonth.charAt(0).toUpperCase() + rawMonth.slice(1);
  return `Miembro desde ${capitalizedMonth} ${parsed.getFullYear()}`;
}

export function ProfilePage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState<ProfileStats | null>(null);

  useEffect(() => {
    let isMounted = true;

    Promise.all([apiClient.listProducts({ limit: 100 }), apiClient.listExpiringProducts(30)])
      .then(([products, expiringProducts]) => {
        if (!isMounted) {
          return;
        }
        setStats({
          total: products.length,
          inUse: products.filter((product) => product.status === "en_uso").length,
          expiring: expiringProducts.length,
        });
      })
      .catch(() => {
        if (isMounted) {
          setStats({ total: 0, inUse: 0, expiring: 0 });
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const avatarInitial = user?.email ? user.email.trim().charAt(0).toUpperCase() : "L";

  return (
    <section className="lux-profile-page" aria-label="Perfil de usuario">
      <header className="lux-screen-header">
        <p className="lux-screen-eyebrow">MI CUENTA</p>
        <h2 className="lux-screen-title">Perfil</h2>
      </header>

      <div className="lux-prism-edge">
        <div className="lux-account-card">
          <div className="lux-avatar" aria-hidden="true">
            <span>{avatarInitial}</span>
          </div>
          <div className="lux-account-info">
            <p className="lux-screen-eyebrow">CUENTA ACTIVA</p>
            <p className="lux-account-email">{user?.email ?? ""}</p>
            <p className="lux-account-since">
              {user ? formatMemberSince(user.created_at) : ""}
            </p>
          </div>
        </div>
      </div>

      <div className="lux-profile-section">
        <p className="lux-section-eyebrow">RESUMEN DE TU NECESER</p>
        <div className="lux-metrics-grid">
          <div className="lux-stat-card">
            <p className="lux-stat-value">{stats ? stats.total : "—"}</p>
            <p className="lux-stat-label">Productos</p>
          </div>
          <div className="lux-stat-card">
            <p className="lux-stat-value">{stats ? stats.inUse : "—"}</p>
            <p className="lux-stat-label">En uso</p>
          </div>
          <div className="lux-stat-card lux-stat-card--warn">
            <p className="lux-stat-value">{stats ? stats.expiring : "—"}</p>
            <p className="lux-stat-label">Por vencer</p>
          </div>
        </div>
      </div>

      <button
        type="button"
        className="lux-expiring-card"
        onClick={() => navigate("/inventory?expiring=true")}
      >
        <span className="lux-expiring-icon" aria-hidden="true">
          <img src="/icon-clock-profile.svg" alt="" width={19} height={19} />
        </span>
        <span className="lux-expiring-copy">
          <span className="lux-feature-title">Próximos vencimientos</span>
          <span className="lux-feature-desc">Ver productos que vencen en 30 días</span>
        </span>
        <img src="/icon-chevron-right.svg" alt="" width={16} height={16} aria-hidden="true" />
      </button>

      <div className="lux-profile-spacer" aria-hidden="true" />

      <div className="lux-session-actions">
        <button
          type="button"
          className="lux-btn-secondary lux-btn-danger-secondary"
          onClick={handleLogout}
        >
          Cerrar sesión
        </button>
        <p className="lux-version-caption">Lux · PWA personal v0.1</p>
      </div>
    </section>
  );
}
