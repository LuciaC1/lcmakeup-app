import { Outlet } from "react-router";
import { BottomNav } from "./BottomNav";

export function MobileLayout() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>Glam Tracker</h1>
      </header>
      <main className="app-main">
        <Outlet />
      </main>
      <BottomNav />
    </div>
  );
}
