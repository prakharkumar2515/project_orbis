import styles from './Solution.module.css';

const CAPABILITIES = [
  {
    id: 'search',
    size: 'large',
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="11" cy="11" r="8"/>
        <line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
    ),
    title: 'Universal Search',
    body: 'Ask any question in natural language. Orbis searches across all your tools simultaneously and surfaces the exact context — with source attribution.',
    demo: {
      query: 'Why did we stop using GraphQL in the auth service?',
      results: [
        { tool: 'Notion', icon: '📄', text: 'Architecture Decision Record · Q3 2025' },
        { tool: 'Slack',  icon: '💬', text: '#backend · 47 messages · Sep 14' },
        { tool: 'GitHub', icon: '🔗', text: 'PR #391 description · "REST migration"' },
      ],
    },
  },
  {
    id: 'loop',
    size: 'small',
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="23 4 23 10 17 10"/>
        <polyline points="1 20 1 14 7 14"/>
        <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
      </svg>
    ),
    title: 'Closed-Loop Sync',
    body: 'Orbis continuously indexes new artifacts in real-time. Every PR, message, doc, and ticket automatically enriches the knowledge graph.',
  },
  {
    id: 'onboarding',
    size: 'large',
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
        <circle cx="8.5" cy="7" r="4"/>
        <polyline points="17 11 19 13 23 9"/>
      </svg>
    ),
    title: 'Quick Project Onboarding',
    body: 'New team members get instant synthesis of active PRs, architecture specs, Slack discussions, and key decision history — eliminating weeks of onboarding drag.',
    demo: {
      query: 'Generate onboarding briefing for #proj-payments-v2',
      results: [
        { tool: 'Orbis Synthesis', icon: '⚡', text: 'Synthesized 42 Notion specs, 184 Slack threads & 12 PRs' },
        { tool: 'Architecture',    icon: '🏗️', text: 'Key decision: OAuth 2.0 PKCE auth flow' },
        { tool: 'Key Contacts',     icon: '👤', text: '@anika (Backend Lead), @marcus (Tech Lead)' },
      ],
    },
  },
  {
    id: 'alerts',
    size: 'small',
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
        <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
      </svg>
    ),
    title: 'Intelligent Alerts',
    body: 'Orbis detects drift between specs, code, and customer calls — and proactively notifies the right person before things go wrong.',
  },
  {
    id: 'ai',
    size: 'full',
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 2l3.09 6.26L22 9.27l-5 4.87L18.18 21 12 17.77 5.82 21 7 14.14l-5-4.87 6.91-1.01L12 2z"/>
      </svg>
    ),
    title: 'AI Reasoning Engine',
    body: 'Beyond search — Orbis reasons across your entire company context to surface insights, predict risks, and recommend next actions aligned with your goals.',
    demo: {
      query: 'What context does the on-call engineer need for the auth outage?',
      results: [
        { tool: 'Jira',   icon: '🎫', text: 'PLAT-847 · Auth service timeout · P0' },
        { tool: 'GitHub', icon: '🔗', text: 'Last deploy: 2h ago · PR #891' },
        { tool: 'Gong',   icon: '📞', text: '3 customer calls mentioning auth this week' },
      ],
    },
  },
];

/**
 * Solution — bento-grid of Orbis capabilities.
 */
const Solution = () => (
  <section id="solution" className={styles.section} aria-labelledby="solution-heading">
    <div className={styles.section__glow} aria-hidden="true" />

    <div className={styles.section__inner}>
      {/* Header */}
      <div className={styles.section__header}>
        <div className={styles.section__tag}>The Solution</div>
        <h2 id="solution-heading" className={styles.section__title}>
          From fragmented silos to a{' '}
          <span className={styles.highlight}>closed-loop intelligence layer</span>
        </h2>
        <p className={styles.section__sub}>
          Orbis connects above all your SaaS tools. It indexes, reasons, and surfaces
          what matters — exactly when you need it.
        </p>
      </div>

      {/* Bento grid */}
      <div className={styles.bento}>
        {CAPABILITIES.map(({ id, size, icon, title, body, demo }) => (
          <div key={id} className={`${styles.cell} ${styles[`cell--${size}`]}`}>
            <div className={styles.cell__icon}>{icon}</div>
            <h3 className={styles.cell__title}>{title}</h3>
            <p className={styles.cell__body}>{body}</p>

            {demo && (
              <div className={styles.demo}>
                <div className={styles.demo__query}>
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="11" cy="11" r="8"/>
                    <line x1="21" y1="21" x2="16.65" y2="16.65"/>
                  </svg>
                  <span>{demo.query}</span>
                  <span className={styles.demo__cursor} aria-hidden="true" />
                </div>
                <div className={styles.demo__results}>
                  {demo.results.map(({ tool, icon: emoji, text }) => (
                    <div key={tool} className={styles.demo__result}>
                      <span className={styles.demo__emoji}>{emoji}</span>
                      <div>
                        <span className={styles.demo__tool}>{tool}</span>
                        <span className={styles.demo__text}>{text}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default Solution;
