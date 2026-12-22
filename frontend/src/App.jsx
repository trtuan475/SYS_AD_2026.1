import { Navigate, Route, Routes } from 'react-router';
import { ROLE_HOME, useAuth } from './auth/AuthContext.jsx';
import AuthLayout from './layouts/AuthLayout.jsx';
import OperationsLayout from './layouts/OperationsLayout.jsx';
import StorefrontLayout from './layouts/StorefrontLayout.jsx';
import HomePage from './pages/HomePage.jsx';
import NotFoundPage from './pages/NotFoundPage.jsx';
import PlaceholderPage from './pages/PlaceholderPage.jsx';
import ProfilePage from './pages/ProfilePage.jsx';
import ShoppingCartPage from './pages/ShoppingCartPage.jsx';
import CheckoutPage from './pages/CheckoutPage.jsx';
import OrderTrackingPage from './pages/OrderTrackingPage.jsx';
import PaymentResultPage from './pages/PaymentResultPage.jsx';
import LoginPage from './pages/auth/LoginPage.jsx';
import RegisterPage from './pages/auth/RegisterPage.jsx';
import OrderManagementPage from './pages/manage/OrderManagementPage.jsx';
import { GuestOnlyRoute, RequireAuth, RequireRole } from './routes/guards.jsx';

/**
 * 16 màn hình (docs/design/component-tree.md) và guard theo docs/design/rbac-matrix.md.
 * Màn hình chưa làm đang dùng <PlaceholderPage>: người phụ trách chỉ cần thay `element` của route đó.
 */
const todo = (title, useCase, owner, route) => <PlaceholderPage title={title} useCase={useCase} owner={owner} route={route} />;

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
        <Route path="/products" element={todo('Sản phẩm', 'U5 · ProductCatalogPage', 'Trần Ngọc Tuấn', '/products')} />
        <Route path="/products/:id" element={todo('Chi tiết sản phẩm', 'U5, U10 · ProductPage', 'Trần Ngọc Tuấn, Trần Quốc Tuấn', '/products/:id')} />

        <Route element={<RequireAuth />}>
          <Route path="/profile" element={<ProfilePage />} />
        </Route>

        <Route element={<RequireRole roles={['CUSTOMER']} />}>
          <Route path="/cart" element={<ShoppingCartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/orders" element={<OrderTrackingPage />} />
          <Route path="/payment/result" element={<PaymentResultPage />} />
          <Route path="/orders/:id/review" element={todo('Đánh giá sản phẩm', 'U9 · ProductReviewPage', 'Lê Hoàng Việt', '/orders/:id/review')} />
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Route>

      <Route element={<RequireRole roles={['STAFF', 'ADMIN']} />}>
        <Route path="/manage" element={<OperationsLayout />}>
          <Route index element={<ManageIndex />} />
          <Route path="orders" element={<OrderManagementPage />} />
          <Route path="products" element={todo('Sản phẩm', 'A1 · ProductManagementPage', 'Trần Ngọc Tuấn', '/manage/products')} />
          <Route path="inventory" element={todo('Tồn kho', 'A2 · InventoryManagementPage', 'Trần Ngọc Tuấn', '/manage/inventory')} />
          <Route element={<RequireRole roles={['ADMIN']} />}>
            <Route path="promotions" element={todo('Khuyến mãi', 'A4 · PromotionManagementPage', 'Lê Hoàng Việt', '/manage/promotions')} />
            <Route path="reports" element={todo('Báo cáo bán hàng', 'A5 · SalesReportPage', 'Lê Hoàng Việt', '/manage/reports')} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
