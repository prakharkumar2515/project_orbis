import Button from '../ui/Button';
import styles from './Hero.module.css';

const ArrowIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <line x1="5" y1="12" x2="19" y2="12" />
    <polyline points="12 5 19 12 12 19" />
  </svg>
);

const PlayIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <polygon points="5 3 19 12 5 21 5 3" />
  </svg>
);

/**
 * Hero — the above-the-fold section.
 * Gradient backdrop + ambient blur orbs + headline + CTAs.
 */
const Hero = () => (
  <section className={styles.hero} aria-labelledby="hero-heading">
    {/* Ambient blur orbs (matching Wonder design) */}
    <div className={styles.hero__orb_left}  aria-hidden="true" />
    <div className={styles.hero__orb_right} aria-hidden="true" />

    {/* Connective Intelligence pill badge */}
    <div className={styles.hero__pill} role="note">
      Connective Intelligence Layer
    </div>

    {/* Main headline */}
    <h1 id="hero-heading" className={styles.hero__heading}>
      The Brain<br />for your company.
    </h1>

    {/* Subtitle */}
    <p className={styles.hero__sub}>
      Orbis unifies fragmented context across different tools like Slack, Linear,
      GitHub, and Notion into a single, queryable intelligence layer.
    </p>

    {/* CTA row */}
    <div className={styles.hero__actions}>
      <Button variant="primary" size="md" icon={<ArrowIcon />}>
        Get Started
      </Button>
      <Button variant="secondary" size="md" icon={<PlayIcon />}>
        Watch Demo
      </Button>
    </div>
  </section>
);

export default Hero;
