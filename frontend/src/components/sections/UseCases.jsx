import { useState } from 'react';
import styles from './UseCases.module.css';

const TABS = [
  {
    id: 'search',
    label: 'Universal Search',
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
    ),
    headline: 'One query. Every tool. Instant context.',
    body: 'Ask anything in plain English. Orbis searches Slack, GitHub, Notion, Jira, Confluence, Gong — simultaneously — and surfaces the exact answer with full source attribution.',
    bullets: [
      'Cross-tool natural language queries',
      'Source-attributed answers with links',
      'Context from conversations, docs & code',
      'Real-time index — always up to date',
    ],
    accent: '#a78bfa',
  },
  {
    id: 'alerts',
    label: 'Drift Alerts',
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
        <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
      </svg>
    ),
    headline: 'Know before things break.',
    body: 'Orbis watches for misalignment between product specs, deployed code, and customer expectations — and notifies the right stakeholder before it becomes an incident.',
    bullets: [
      'Spec-to-code drift detection',
      'Customer call signal surfacing',
      'Proactive risk notifications',
      'Stakeholder-aware routing',
    ],
    accent: '#f87171',
  },
  {
    id: 'onboarding',
    label: 'Instant Onboarding',
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
        <circle cx="9" cy="7" r="4"/>
        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
      </svg>
    ),
    headline: 'Productive in week one, not month three.',
    body: 'New engineers and PMs get instant access to the company\'s entire decision history. No more "why did we do this?" — Orbis knows.',
    bullets: [
      'Automatic context package for new hires',
      'Decision history with full rationale',
      'Team-specific knowledge digests',
      'Zero knowledge loss when people leave',
    ],
    accent: '#34d399',
  },
];

/**
 * UseCases — tabbed "How teams use Orbis" section.
 */
const UseCases = () => {
  const [activeTab, setActiveTab] = useState('search');
  const active = TABS.find(t => t.id === activeTab);

  return (
    <section id="use-cases" className={styles.section} aria-labelledby="usecases-heading">
      <div className={styles.section__inner}>
        {/* Header */}
        <div className={styles.section__header}>
          <div className={styles.section__tag}>How teams use Orbis</div>
          <h2 id="usecases-heading" className={styles.section__title}>
            Built for every team that loses time
            <span className={styles.highlight}> to missing context</span>
          </h2>
        </div>

        {/* Tab switcher */}
        <div className={styles.tabs} role="tablist" aria-label="Use case tabs">
          {TABS.map(({ id, label, icon }) => (
            <button
              key={id}
              role="tab"
              id={`tab-${id}`}
              aria-selected={activeTab === id}
              aria-controls={`tabpanel-${id}`}
              className={`${styles.tab} ${activeTab === id ? styles['tab--active'] : ''}`}
              onClick={() => setActiveTab(id)}
            >
              {icon}
              {label}
            </button>
          ))}
        </div>

        {/* Tab content */}
        <div
          key={activeTab}
          id={`tabpanel-${activeTab}`}
          role="tabpanel"
          aria-labelledby={`tab-${activeTab}`}
          className={styles.panel}
        >
          <div className={styles.panel__text}>
            <h3 className={styles.panel__headline} style={{ '--accent': active.accent }}>
              {active.headline}
            </h3>
            <p className={styles.panel__body}>{active.body}</p>
            <ul className={styles.panel__bullets}>
              {active.bullets.map((b) => (
                <li key={b} className={styles.panel__bullet}>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ color: active.accent, flexShrink: 0 }}>
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                  {b}
                </li>
              ))}
            </ul>
          </div>

          <div className={styles.panel__visual}>
            <div className={styles.panel__card} style={{ '--accent': active.accent }}>
              <div className={styles.panel__card_header}>
                <div className={styles.panel__card_dot} style={{ background: active.accent }} />
                <span>Orbis · {active.label}</span>
              </div>
              <div className={styles.panel__card_content}>
                {active.bullets.map((b, i) => (
                  <div key={b} className={styles.panel__card_row} style={{ animationDelay: `${i * 0.1}s` }}>
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ color: active.accent }}>
                      <polyline points="20 6 9 17 4 12"/>
                    </svg>
                    <span>{b}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default UseCases;
