import { Navigate, Route, Routes } from 'react-router';
import { ROLE_HOME, useAuth } from './auth/AuthContext.jsx';
import AuthLayout from './layouts/AuthLayout.jsx';
import OperationsLayout from './layouts/OperationsLayout.jsx';
import StorefrontLayout from './layouts/StorefrontLayout.jsx';
import HomePage from './pages/HomePage.jsx';
import NotFoundPage from './pages/NotFoundPage.jsx';
import ProductCatalogPage from './pages/ProductCatalogPage.jsx';
import ProductPage from './pages/ProductPage.jsx';
import ProductReviewPage from './pages/ProductReviewPage.jsx';
import ProfilePage from './pages/ProfilePage.jsx';
import ShoppingCartPage from './pages/ShoppingCartPage.jsx';
import CheckoutPage from './pages/CheckoutPage.jsx';
import OrderTrackingPage from './pages/OrderTrackingPage.jsx';
import PaymentResultPage from './pages/PaymentResultPage.jsx';
import LoginPage from './pages/auth/LoginPage.jsx';
import RegisterPage from './pages/auth/RegisterPage.jsx';
import InventoryManagementPage from './pages/manage/InventoryManagementPage.jsx';
import OrderManagementPage from './pages/manage/OrderManagementPage.jsx';
import ProductManagementPage from './pages/manage/ProductManagementPage.jsx';
import PromotionManagementPage from './pages/manage/PromotionManagementPage.jsx';
import SalesReportPage from './pages/manage/SalesReportPage.jsx';
import { GuestOnlyRoute, RequireAuth, RequireRole } from './routes/guards.jsx';

/**
 * 16 màn hình (docs/design/component-tree.md) và guard theo docs/design/rbac-matrix.md.
 */
function ManageIndex() {
  const { currentUser } = useAuth();
  return <Navigate to={ROLE_HOME[currentUser.role]} replace />;
}

export default function App() {
  return (
    <Routes>
      <Route element={<GuestOnlyRoute />}>
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>
      </Route>

      <Route element={<StorefrontLayout />}>
        <Route index element={<HomePage />} />
        <Route path="/products" element={<ProductCatalogPage />} />
        <Route path="/products/:id" element={<ProductPage />} />

        <Route element={<RequireAuth />}>
          <Route path="/profile" element={<ProfilePage />} />
        </Route>

        <Route element={<RequireRole roles={['CUSTOMER']} />}>
          <Route path="/cart" element={<ShoppingCartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/orders" element={<OrderTrackingPage />} />
          <Route path="/payment/result" element={<PaymentResultPage />} />
          <Route path="/orders/:id/review" element={<ProductReviewPage />} />
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Route>

      <Route element={<RequireRole roles={['STAFF', 'ADMIN']} />}>
        <Route path="/manage" element={<OperationsLayout />}>
          <Route index element={<ManageIndex />} />
          <Route path="orders" element={<OrderManagementPage />} />
          <Route path="products" element={<ProductManagementPage />} />
          <Route path="inventory" element={<InventoryManagementPage />} />
          <Route element={<RequireRole roles={['ADMIN']} />}>
            <Route path="promotions" element={<PromotionManagementPage />} />
            <Route path="reports" element={<SalesReportPage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
