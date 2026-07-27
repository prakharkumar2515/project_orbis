import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import OrbisLogo from '../../assets/OrbisLogo';
import { API_ENDPOINTS } from '../../config/api';
import styles from './LoginPage.module.css';

/* --- Icon sub-components (keep markup clean) --- */
const MailIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
    <polyline points="22,6 12,13 2,6" />
  </svg>
);

const LockIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
    <path d="M7 11V7a5 5 0 0 1 10 0v4" />
  </svg>
);

const EyeIcon = ({ show }) =>
  show ? (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94" />
      <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
      <line x1="1" y1="1" x2="23" y2="23" />
    </svg>
  ) : (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );

const ArrowIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <line x1="5" y1="12" x2="19" y2="12" />
    <polyline points="12 5 19 12 12 19" />
  </svg>
);

/**
 * LoginPage — full-page login screen matching the Orbis Login design.
 *
 * Layout: centered card on a dot-grid + gradient-orb background.
 * Form: email + password with show/hide toggle → "Initialize Session" CTA.
 */
const LoginPage = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const response = await fetch(API_ENDPOINTS.LOGIN, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: email,
          password: password,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('orbis_token', data.access_token);
        localStorage.setItem('orbis_user', JSON.stringify(data.user));
        navigate('/console');
      } else {
        const errData = await response.json().catch(() => ({}));
        setError(errData.detail || 'Authentication failed. Please check credentials.');
      }
    } catch (err) {
      console.error(err);
      setError('Connection refused. Is the backend server running on port 8000?');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.page} aria-label="Login">
      {/* Ambient gradient orbs */}
      <div className={styles.page__orb_left}  aria-hidden="true" />
      <div className={styles.page__orb_right} aria-hidden="true" />

      {/* Dot-grid background */}
      <div className={styles.page__grid} aria-hidden="true">
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="login-dot-grid" width="32" height="32" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1.5" fill="rgba(0,0,0,0.08)" />
            </pattern>
            <radialGradient id="login-fade-grad" cx="50%" cy="50%" r="50%">
              <stop offset="0%"   stopColor="white" stopOpacity="1" />
              <stop offset="35%"  stopColor="white" stopOpacity="1" />
              <stop offset="80%"  stopColor="white" stopOpacity="0" />
            </radialGradient>
            <mask id="login-fade-mask">
              <rect width="100%" height="100%" fill="url(#login-fade-grad)" />
            </mask>
          </defs>
          <rect width="100%" height="100%" fill="url(#login-dot-grid)" mask="url(#login-fade-mask)" />
        </svg>
      </div>

      {/* Centered content */}
      <main className={styles.page__main} aria-labelledby="login-heading">
        <div className={styles.card}>

          {/* Logo */}
          <div className={styles.card__logo}>
            <OrbisLogo size={48} id="login" />
            <span className={styles.card__wordmark}>Orbis</span>
          </div>

          {/* Form */}
          <form
            id="login-heading"
            className={styles.form}
            onSubmit={handleSubmit}
            noValidate
            aria-label="Sign in form"
          >
            {/* Email */}
            <div className={styles.field}>
              <label htmlFor="email" className={styles.field__label}>Email</label>
              <div className={styles.field__input_wrap}>
                <span className={styles.field__icon}><MailIcon /></span>
                <input
                  id="email"
                  type="email"
                  className={styles.field__input}
                  placeholder="username@company.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            {/* Password */}
            <div className={styles.field}>
              <label htmlFor="password" className={styles.field__label}>Password</label>
              <div className={styles.field__input_wrap}>
                <span className={styles.field__icon}><LockIcon /></span>
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  className={styles.field__input}
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete="current-password"
                  required
                />
                <button
                  type="button"
                  className={styles.field__toggle}
                  onClick={() => setShowPassword((s) => !s)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  <EyeIcon show={showPassword} />
                </button>
              </div>
            </div>

            {/* Error message */}
            {error && (
              <p className={styles.form__error} role="alert">{error}</p>
            )}

            {/* Submit */}
            <button
              type="submit"
              className={styles.submit}
              disabled={isLoading}
              aria-busy={isLoading}
            >
              <span>{isLoading ? 'Initializing…' : 'Initialize Session'}</span>
              {!isLoading && <ArrowIcon />}
              {isLoading && <span className={styles.submit__spinner} aria-hidden="true" />}
            </button>
          </form>

          {/* Footer links */}
          <div className={styles.card__footer}>
            <a href="#" className={styles.card__link}>Forgot password?</a>
            <span className={styles.card__sep} aria-hidden="true">·</span>
            <a href="#" className={styles.card__link}>Request access</a>
          </div>

        </div>
      </main>
    </div>
  );
};

export default LoginPage;
