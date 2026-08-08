import { Link } from 'react-router-dom';
import styles from './Hero.module.css';

/* ── Orbis SVG logo (inline for hero background) ──────────── */
const HeroLogo = () => (
  <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg" className={styles.hero__logo_svg}>
    <defs>
      <linearGradient id="hero-orb-grad" x1="-60" y1="60" x2="60" y2="-60" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#4285F4" />
        <stop offset="25%" stopColor="#9B72CB" />
        <stop offset="50%" stopColor="#D91480" />
        <stop offset="75%" stopColor="#EA4335" />
        <stop offset="100%" stopColor="#F2A900" />
      </linearGradient>
    </defs>
    <g transform="translate(60, 60) rotate(-25)">
      <g transform="scale(1, 0.25)">
        <path d="M -54,0 A 54,54 0 0,1 54,0" stroke="url(#hero-orb-grad)" strokeWidth="4" />
        <path d="M -40,0 A 40,40 0 0,1 40,0" stroke="url(#hero-orb-grad)" strokeWidth="12" />
      </g>
      <circle cx="0" cy="0" r="26" fill="url(#hero-orb-grad)" />
      <g transform="scale(1, 0.25)">
        <path d="M -40,0 A 40,40 0 0,0 40,0" stroke="url(#hero-orb-grad)" strokeWidth="12" />
        <path d="M -54,0 A 54,54 0 0,0 54,0" stroke="url(#hero-orb-grad)" strokeWidth="4" />
      </g>
    </g>
  </svg>
);

/* ── Glass context card 1 — Slack message ───────────────────── */
const SlackCard = () => (
  <div className={`${styles.glass_card} ${styles.glass_card__slack}`}>
    <div className={styles.glass_card__header}>
      <div className={styles.glass_card__source}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" style={{ color: '#4A154B' }}>
          <path d="M5.042 15.165a2.528 2.528 0 0 1-2.52 2.523A2.528 2.528 0 0 1 0 15.165a2.527 2.527 0 0 1 2.522-2.52h2.52v2.52zm1.271 0a2.527 2.527 0 0 1 2.521-2.52 2.527 2.527 0 0 1 2.521 2.52v6.313A2.528 2.528 0 0 1 8.834 24a2.528 2.528 0 0 1-2.521-2.522v-6.313zM8.834 5.042a2.528 2.528 0 0 1-2.521-2.52A2.528 2.528 0 0 1 8.834 0a2.528 2.528 0 0 1 2.521 2.522v2.52H8.834zm0 1.271a2.528 2.528 0 0 1 2.521 2.521 2.528 2.528 0 0 1-2.521 2.521H2.522A2.528 2.528 0 0 1 0 8.834a2.528 2.528 0 0 1 2.522-2.521h6.312zm10.122 2.521a2.528 2.528 0 0 1 2.522-2.521A2.528 2.528 0 0 1 24 8.834a2.528 2.528 0 0 1-2.522 2.521h-2.522V8.834zm-1.268 0a2.528 2.528 0 0 1-2.523 2.521 2.527 2.527 0 0 1-2.52-2.521V2.522A2.527 2.527 0 0 1 15.165 0a2.528 2.528 0 0 1 2.523 2.522v6.312zm-2.523 10.122a2.528 2.528 0 0 1 2.523 2.522A2.528 2.528 0 0 1 15.165 24a2.527 2.527 0 0 1-2.52-2.522v-2.522h2.52zm0-1.268a2.527 2.527 0 0 1-2.52-2.523 2.526 2.526 0 0 1 2.52-2.52h6.313A2.527 2.527 0 0 1 24 15.165a2.528 2.528 0 0 1-2.522 2.523h-6.313z" />
        </svg>
        <span>Slack · #engineering</span>
      </div>
      <span className={styles.glass_card__time}>2m ago</span>
    </div>
    <div className={styles.glass_card__body}>
      <div className={styles.glass_card__avatar} style={{ background: 'linear-gradient(135deg,#4285F4,#9B72CB)' }}>A</div>
      <div>
        <span className={styles.glass_card__name}>Anika R.</span>
        <p className={styles.glass_card__msg}>Does anyone know why we pivoted away from GraphQL in Q3?</p>
      </div>
    </div>
    <div className={styles.glass_card__orbis_response}>
      <svg width="12" height="12" viewBox="0 0 120 120" fill="none">
        <defs><linearGradient id="r1" x1="0" y1="0" x2="120" y2="120"><stop stopColor="#9B72CB" /><stop offset="1" stopColor="#D91480" /></linearGradient></defs>
        <circle cx="60" cy="60" r="56" fill="url(#r1)" opacity=".9" />
      </svg>
      <span>Orbis found 3 artifacts from Notion, Jira & GitHub</span>
      <span className={styles.glass_card__badge}>Instant</span>
    </div>
  </div>
);

/* ── Glass context card 2 — GitHub PR ────────────────────────── */
const GitHubCard = () => (
  <div className={`${styles.glass_card} ${styles.glass_card__github}`}>
    <div className={styles.glass_card__header}>
      <div className={styles.glass_card__source}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z" />
        </svg>
        <span>GitHub · PR #847</span>
      </div>
      <span className={`${styles.glass_card__badge} ${styles['glass_card__badge--green']}`}>Merged</span>
    </div>
    <div className={styles.glass_card__pr}>
      <span className={styles.glass_card__pr_title}>refactor: migrate auth to OAuth 2.0 + PKCE</span>
      <div className={styles.glass_card__pr_meta}>
        <span>+412 −89</span>
        <span>·</span>
        <span>Linked to Notion spec & Jira PLAT-291</span>
      </div>
    </div>
  </div>
);

/* ── Glass context card 3 — Quick Project Onboarding ─────────── */
const OnboardingCard = () => (
  <div className={`${styles.glass_card} ${styles.glass_card__onboarding}`}>
    <div className={styles.glass_card__header}>
      <div className={styles.glass_card__source}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: '#34d399' }}>
          <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
          <circle cx="8.5" cy="7" r="4" />
          <polyline points="17 11 19 13 23 9" />
        </svg>
        <span>Orbis Engine · Project Onboarding</span>
      </div>
      <span className={`${styles.glass_card__badge} ${styles['glass_card__badge--green']}`}>Ready</span>
    </div>
    <div className={styles.glass_card__body}>
      <div>
        <span className={styles.glass_card__name}>⚡ Instant Briefing: #proj-payments-v2</span>
        <p className={styles.glass_card__msg}>Indexed 42 specs, 184 Slack threads, 12 PRs. Complete project context synthesized for new team members.</p>
      </div>
    </div>
    <div className={styles.glass_card__orbis_response}>
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ color: '#34d399' }}>
        <polyline points="20 6 9 17 4 12" />
      </svg>
      <span>Onboarded in 10s · Zero tribal knowledge needed</span>
    </div>
  </div>
);

/**
 * Hero — glassmorphic dark hero section.
 * Animated gradient glow bg + background watermark logo + floating glass context cards.
 */
const Hero = () => (
  <section className={styles.hero} aria-labelledby="hero-heading">
    {/* Background ambient logo watermark */}
    <div className={styles.hero__bg_logo} aria-hidden="true">
      <HeroLogo />
    </div>

    {/* Ambient gradient orbs */}
    <div className={styles.hero__glow_purple} aria-hidden="true" />
    <div className={styles.hero__glow_blue} aria-hidden="true" />
    <div className={styles.hero__glow_pink} aria-hidden="true" />

    {/* Grid overlay */}
    <div className={styles.hero__grid} aria-hidden="true" />

    <div className={styles.hero__inner}>
      {/* Left: text content */}
      <div className={styles.hero__content}>
        {/* Pill badge */}
        <div className={styles.hero__pill} role="note">
          <div className={styles.hero__pill_dot} />
          <span>Connective Intelligence Layer</span>
        </div>

        <h1 id="hero-heading" className={styles.hero__heading}>
          Enterprise context,<br />
          <span className={styles.hero__heading_grad}>finally legible.</span>
        </h1>

        <p className={styles.hero__sub}>
          Orbis connects your 15+ SaaS tools into a single closed-loop intelligence layer.
          Any question, any context — answered instantly.
        </p>

        {/* Stat row */}
        <div className={styles.hero__stats}>
          <div className={styles.hero__stat}>
            <span className={styles.hero__stat_num}>15+</span>
            <span className={styles.hero__stat_label}>Tools unified</span>
          </div>
          <div className={styles.hero__stat_divider} />
          <div className={styles.hero__stat}>
            <span className={styles.hero__stat_num}>10×</span>
            <span className={styles.hero__stat_label}>Faster context retrieval</span>
          </div>
          <div className={styles.hero__stat_divider} />
          <div className={styles.hero__stat}>
            <span className={styles.hero__stat_num}>0</span>
            <span className={styles.hero__stat_label}>Tribal knowledge silos</span>
          </div>
        </div>

        {/* CTAs */}
        <div className={styles.hero__actions}>
          <Link to="/login" className={styles.hero__cta_primary} id="hero-cta-primary">
            Sign In
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </Link>
          <a href="#product" className={styles.hero__cta_secondary} id="hero-cta-secondary">
            See how it works
          </a>
        </div>
      </div>

      {/* Right: floating glass cards */}
      <div className={styles.hero__cards} aria-hidden="true">
        <SlackCard />
        <GitHubCard />
        <OnboardingCard />
        {/* Live count chip */}
        <div className={styles.hero__live_chip}>
          <span className={styles.hero__live_dot} />
          <span>Live syncing 3,847 artifacts</span>
        </div>
      </div>
    </div>

    {/* Scroll indicator */}
    <div className={styles.hero__scroll} aria-hidden="true">
      <div className={styles.hero__scroll_line} />
    </div>
  </section>
);

export default Hero;
