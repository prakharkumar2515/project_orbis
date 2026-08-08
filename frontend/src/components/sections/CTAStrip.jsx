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
                <stop offset="0%" stopColor="#4285F4" />
                <stop offset="25%" stopColor="#9B72CB" />
                <stop offset="50%" stopColor="#D91480" />
                <stop offset="75%" stopColor="#EA4335" />
                <stop offset="100%" stopColor="#F2A900" />
              </linearGradient>
            </defs>
            <g transform="translate(60, 60) rotate(-25)">
              <g transform="scale(1, 0.25)">
                <path d="M -54,0 A 54,54 0 0,1 54,0" stroke="url(#cta-orb-grad)" strokeWidth="4" />
                <path d="M -40,0 A 40,40 0 0,1 40,0" stroke="url(#cta-orb-grad)" strokeWidth="12" />
              </g>
              <circle cx="0" cy="0" r="26" fill="url(#cta-orb-grad)" />
              <g transform="scale(1, 0.25)">
                <path d="M -40,0 A 40,40 0 0,0 40,0" stroke="url(#cta-orb-grad)" strokeWidth="12" />
                <path d="M -54,0 A 54,54 0 0,0 54,0" stroke="url(#cta-orb-grad)" strokeWidth="4" />
              </g>
            </g>
          </svg>
        </div>

        <h2 id="cta-heading" className={styles.section__title}>
          Make your company's knowledge
          <span className={styles.highlight}> instantly legible.</span>
        </h2>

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
