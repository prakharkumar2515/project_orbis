import { Link } from 'react-router-dom';
import OrbisLogo from '../../assets/OrbisLogo';
import styles from './Navbar.module.css';

const NAV_LINKS = [
  { label: 'Product',      href: '#product' },
  { label: 'Use Cases',    href: '#use-cases' },
  { label: 'Integrations', href: '#integrations' },
];

/**
 * Navbar — sticky top navigation bar.
 * Matches the Wonder design exactly: Logo · Nav · Sign In CTA.
 */
const Navbar = () => (
  <header className={styles.navbar} role="banner">
    <div className={styles.navbar__brand}>
      <OrbisLogo size={32} id="navbar" />
      <span className={styles.navbar__wordmark}>Orbis</span>
    </div>

    <nav className={styles.navbar__nav} aria-label="Primary navigation">
      {NAV_LINKS.map(({ label, href }) => (
        <a key={href} href={href} className={styles.navbar__link}>
          {label}
        </a>
      ))}
    </nav>

    <Link to="/login" className={styles.navbar__cta} aria-label="Sign in to Orbis">
      Sign In
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <line x1="5" y1="12" x2="19" y2="12" />
        <polyline points="12 5 19 12 12 19" />
      </svg>
    </Link>
  </header>
);

export default Navbar;
