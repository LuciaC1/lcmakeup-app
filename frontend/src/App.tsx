import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { MobileLayout } from "./components/MobileLayout";
import { ProtectedRoute, PublicOnlyRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./hooks/useAuth";
import { InventoryPage } from "./pages/Inventory";
import { LoginPage } from "./pages/Login";
import { LooksPage } from "./pages/Looks";
import { ProductDetailPage } from "./pages/ProductDetail";
import { ProductFormPage } from "./pages/ProductForm";
import { ProfilePage } from "./pages/Profile";

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<PublicOnlyRoute />}>
            <Route path="/login" element={<LoginPage />} />
          </Route>

          <Route element={<ProtectedRoute />}>
            <Route element={<MobileLayout />}>
              <Route index element={<Navigate to="/inventory" replace />} />
              <Route path="/inventory" element={<InventoryPage />} />
              <Route path="/looks" element={<LooksPage />} />
              <Route path="/profile" element={<ProfilePage />} />
            </Route>

            <Route path="/products/new" element={<ProductFormPage />} />
            <Route path="/products/:productId" element={<ProductDetailPage />} />
            <Route path="/products/:productId/edit" element={<ProductFormPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/inventory" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
