import { NavLink } from "react-router";

const NAV_ITEMS = [
  {
    to: "/inventory",
    label: "Mi Neceser",
    icon: "/nav-neceser.svg",
    activeIcon: "/nav-neceser-active.svg",
  },
  {
    to: "/profile",
    label: "Perfil",
    icon: "/nav-perfil.svg",
    activeIcon: "/nav-perfil-active.svg",
  },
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
          {({ isActive }) => (
            <>
              <span
                className={
                  isActive
                    ? "bottom-nav__indicator bottom-nav__indicator--active"
                    : "bottom-nav__indicator"
                }
                aria-hidden="true"
              />
              <img
                src={isActive ? item.activeIcon : item.icon}
                alt=""
                width={22}
                height={22}
                aria-hidden="true"
              />
              <span>{item.label}</span>
            </>
          )}
        </NavLink>
      ))}
    </nav>
  );
}
