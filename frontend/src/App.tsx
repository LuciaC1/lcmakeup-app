import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { MobileLayout } from "./components/MobileLayout";
import { InventoryPage } from "./pages/Inventory";
import { LoginPage } from "./pages/Login";
import { LooksPage } from "./pages/Looks";
import { ProfilePage } from "./pages/Profile";

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MobileLayout />}>
          <Route index element={<Navigate to="/inventory" replace />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/inventory" element={<InventoryPage />} />
          <Route path="/looks" element={<LooksPage />} />
          <Route path="/profile" element={<ProfilePage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
