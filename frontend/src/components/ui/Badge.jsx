import styles from './Badge.module.css';

/**
 * Badge — pill label for section tags (e.g. "New Employee Onboarding").
 */
const Badge = ({ children, className = '' }) => (
  <span className={`${styles.badge} ${className}`}>{children}</span>
);

export default Badge;
