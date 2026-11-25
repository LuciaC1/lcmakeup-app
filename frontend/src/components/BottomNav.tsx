import { NavLink } from "react-router";

const NAV_ITEMS = [
  { to: "/inventory", label: "Inventario" },
  { to: "/looks", label: "Looks" },
  { to: "/profile", label: "Perfil" },
  { to: "/login", label: "Acceso" },
];

export function BottomNav() {
  return (
    <nav className="bottom-nav" aria-label="Navegación principal">
      {NAV_ITEMS.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          className={({ isActive }) =>
            isActive ? "bottom-nav__link bottom-nav__link--active" : "bottom-nav__link"
          }
        >
          <span>{item.label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
