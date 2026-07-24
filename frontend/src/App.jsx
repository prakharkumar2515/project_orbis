import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import LandingPage from './components/pages/LandingPage';
import LoginPage from './components/pages/LoginPage';
import ConsolePage from './components/console/ConsolePage';

/**
 * Route protector wrapper. Checks localStorage for standard Orbis session token.
 */
const ProtectedRoute = ({ children }) => {
  const token = localStorage.getItem('orbis_token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

/**
 * App — root component.
 * Owns all client-side routing. Pages are composed inside their own page components.
 *
 * Routes:
 *   /        → LandingPage
 *   /login   → LoginPage
 *   /console → ConsolePage (Protected)
 *   *        → redirect to /
 */
const App = () => (
  <BrowserRouter>
    <Routes>
      <Route path="/"        element={<LandingPage />} />
      <Route path="/login"   element={<LoginPage />} />
      <Route
        path="/console"
        element={
          <ProtectedRoute>
            <ConsolePage />
          </ProtectedRoute>
        }
      />
      <Route path="*"        element={<Navigate to="/" replace />} />
    </Routes>
  </BrowserRouter>
);

export default App;

