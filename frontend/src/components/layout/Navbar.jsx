import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import OrbisLogo from '../../assets/OrbisLogo';
import styles from './Navbar.module.css';

const NAV_LINKS = [
  { label: 'Product',      href: '#product' },
  { label: 'Use Cases',    href: '#use-cases' },
  { label: 'Integrations', href: '#integrations' },
];

/**
 * Navbar — transparent on top, frosted glass on scroll.
 */
const Navbar = () => {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 24);
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <header className={`${styles.navbar} ${scrolled ? styles['navbar--scrolled'] : ''}`} role="banner">
      <div className={styles.navbar__inner}>
        {/* Brand */}
        <a href="#" className={styles.navbar__brand} aria-label="Orbis home">
          <OrbisLogo size={28} id="navbar" />
          <span className={styles.navbar__wordmark}>Orbis</span>
        </a>

        {/* Nav links */}
        <nav className={styles.navbar__nav} aria-label="Primary navigation">
          {NAV_LINKS.map(({ label, href }) => (
            <a key={href} href={href} className={styles.navbar__link}>{label}</a>
          ))}
        </nav>

        {/* CTAs */}
        <div className={styles.navbar__actions}>
          <Link to="/login" className={styles.navbar__signin}>Sign In</Link>
          <Link to="/login" className={styles.navbar__cta} aria-label="Request early access">
            Request Access
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </Link>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
