import { Outlet } from "react-router";
import { BottomNav } from "./BottomNav";

export function MobileLayout() {
  return (
    <div className="app-shell">
      <main className="app-main">
        <Outlet />
      </main>
      <BottomNav />
    </div>
  );
}
