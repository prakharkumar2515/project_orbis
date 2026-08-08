import { useState } from 'react';
import { Link } from 'react-router-dom';
import styles from './CTAStrip.module.css';

/**
 * CTAStrip — "Request Early Access" final CTA section.
 */
const CTAStrip = () => {
  const [email, setEmail] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (email.trim()) setSubmitted(true);
  };

  return (
    <section className={styles.section} aria-labelledby="cta-heading">
      {/* Glow */}
      <div className={styles.section__glow} aria-hidden="true" />

      <div className={styles.section__inner}>
        {/* Orbis orb */}
        <div className={styles.section__orb} aria-hidden="true">
          <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg" style={{ width: 64, height: 64 }}>
            <defs>
              <linearGradient id="cta-orb-grad" x1="-60" y1="60" x2="60" y2="-60" gradientUnits="userSpaceOnUse">
                <stop offset="0%"   stopColor="#4285F4"/>
                <stop offset="25%"  stopColor="#9B72CB"/>
                <stop offset="50%"  stopColor="#D91480"/>
                <stop offset="75%"  stopColor="#EA4335"/>
                <stop offset="100%" stopColor="#F2A900"/>
              </linearGradient>
            </defs>
            <g transform="translate(60, 60) rotate(-25)">
              <g transform="scale(1, 0.25)">
                <path d="M -54,0 A 54,54 0 0,1 54,0" stroke="url(#cta-orb-grad)" strokeWidth="4"/>
                <path d="M -40,0 A 40,40 0 0,1 40,0" stroke="url(#cta-orb-grad)" strokeWidth="12"/>
              </g>
              <circle cx="0" cy="0" r="26" fill="url(#cta-orb-grad)"/>
              <g transform="scale(1, 0.25)">
                <path d="M -40,0 A 40,40 0 0,0 40,0" stroke="url(#cta-orb-grad)" strokeWidth="12"/>
                <path d="M -54,0 A 54,54 0 0,0 54,0" stroke="url(#cta-orb-grad)" strokeWidth="4"/>
              </g>
            </g>
          </svg>
        </div>

        <h2 id="cta-heading" className={styles.section__title}>
          Make your company's knowledge
          <span className={styles.highlight}> instantly legible.</span>
        </h2>

        <p className={styles.section__sub}>
          Join the waitlist. We're onboarding early teams now.
        </p>

        {submitted ? (
          <div className={styles.section__success}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: '#34d399' }}>
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
              <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
            <span>You're on the list! We'll be in touch shortly.</span>
          </div>
        ) : (
          <form className={styles.section__form} onSubmit={handleSubmit} aria-label="Early access waitlist">
            <input
              id="cta-email"
              type="email"
              className={styles.section__input}
              placeholder="work@company.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              aria-label="Work email address"
            />
            <button type="submit" className={styles.section__btn} id="cta-submit-btn">
              Request Access
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </button>
          </form>
        )}

        <p className={styles.section__note}>
          No credit card required · SOC 2 Type II in progress · Enterprise-ready
        </p>

        {/* Sign in option */}
        <p className={styles.section__signin}>
          Already have access?{' '}
          <Link to="/login" className={styles.section__signin_link}>Sign in →</Link>
        </p>
      </div>
    </section>
  );
};

export default CTAStrip;
