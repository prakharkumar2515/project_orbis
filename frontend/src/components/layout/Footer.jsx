import OrbisLogo from '../../assets/OrbisLogo';
import styles from './Footer.module.css';

const FOOTER_LINKS = {
  Product:   ['Features', 'Integrations', 'Changelog', 'Pricing'],
  Company:   ['About', 'Blog', 'Careers', 'Press'],
  Resources: ['Documentation', 'API Reference', 'Community', 'Status'],
  Legal:     ['Privacy Policy', 'Terms of Service', 'Security'],
};

/**
 * Footer — site-wide footer with column navigation.
 */
const Footer = () => (
  <footer className={styles.footer} role="contentinfo">
    <div className={styles.footer__top}>
      {/* Brand column */}
      <div className={styles.footer__brand}>
        <div className={styles.footer__logo}>
          <OrbisLogo size={28} id="footer" />
          <span className={styles.footer__wordmark}>Orbis</span>
        </div>
        <p className={styles.footer__tagline}>
          The connective intelligence layer for modern enterprises.
        </p>
      </div>

      {/* Link columns */}
      {Object.entries(FOOTER_LINKS).map(([category, links]) => (
        <div key={category} className={styles.footer__col}>
          <h3 className={styles.footer__col_title}>{category}</h3>
          <ul className={styles.footer__col_list}>
            {links.map((link) => (
              <li key={link}>
                <a href="#" className={styles.footer__col_link}>{link}</a>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>

    <div className={styles.footer__bottom}>
      <p className={styles.footer__copyright}>
        © {new Date().getFullYear()} Orbis. All rights reserved.
      </p>
      <p className={styles.footer__made}>
        Built with care for modern teams.
      </p>
    </div>
  </footer>
);

export default Footer;
