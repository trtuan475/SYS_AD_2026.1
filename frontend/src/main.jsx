// Style nền phải nạp trước mọi component để CSS riêng của layout/trang được phép ghi đè.
import './styles/tokens.css';
import './styles/base.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router';
import { Toaster } from 'sonner';
import App from './App.jsx';
import { AuthProvider } from './auth/AuthContext.jsx';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
      <Toaster
        position="top-center"
        toastOptions={{ style: { fontFamily: 'var(--font-sans)', borderRadius: 'var(--radius)' } }}
      />
    </BrowserRouter>
  </StrictMode>,
);
