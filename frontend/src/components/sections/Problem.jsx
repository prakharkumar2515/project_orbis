import styles from './Problem.module.css';

const PROBLEMS = [
  {
    id: 'fragmentation',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <rect x="2" y="3" width="20" height="14" rx="2"/>
        <line x1="8" y1="21" x2="16" y2="21"/>
        <line x1="12" y1="17" x2="12" y2="21"/>
      </svg>
    ),
    stat: '15–20+',
    statLabel: 'disconnected tools',
    title: 'Tool Sprawl & Fragmentation',
    body: 'Specs live in Notion, tasks in Jira, discussions in Slack, code in GitHub, calls in Gong. Every tool is an isolated island with zero cross-tool legibility.',
    tag: 'Zero cross-tool search',
  },
  {
    id: 'search',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="11" cy="11" r="8"/>
        <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        <line x1="11" y1="8" x2="11" y2="14"/>
        <line x1="8" y1="11" x2="14" y2="11"/>
      </svg>
    ),
    stat: '3.5h',
    statLabel: 'lost per employee / week',
    title: 'Impossible Cross-Search',
    body: 'Decisions happen organically across conversations. Finding historical rationale for why a product decision was made is frustrating or simply impossible.',
    tag: 'Context buried forever',
  },
  {
    id: 'tribal',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
        <circle cx="9" cy="7" r="4"/>
        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
      </svg>
    ),
    stat: '62%',
    statLabel: 'rely on tribal memory',
    title: 'Tribal Knowledge Dependency',
    body: 'Employees DM teammates: "Has anyone worked on this?" When key people leave, critical company context leaves with them — permanently.',
    tag: 'High friction & churn',
  },
];

/**
 * Problem — "The Fragmentation Problem" section.
 */
const Problem = () => (
  <section id="product" className={styles.section} aria-labelledby="problem-heading">
    {/* Background accent */}
    <div className={styles.section__glow} aria-hidden="true" />

    <div className={styles.section__inner}>
      {/* Header */}
      <div className={styles.section__header}>
        <div className={styles.section__tag}>The Problem</div>
        <h2 id="problem-heading" className={styles.section__title}>
          Your company's knowledge is{' '}
          <span className={styles.highlight}>completely fragmented</span>
        </h2>
        <p className={styles.section__sub}>
          Modern enterprises don't lack tools — they have too many. When context is fragmented
          across 15–20 apps, employees give up searching and default to guessing.
        </p>
      </div>

      {/* Cards */}
      <div className={styles.cards}>
        {PROBLEMS.map(({ id, icon, stat, statLabel, title, body, tag }) => (
          <div key={id} className={styles.card}>
            <div className={styles.card__icon}>{icon}</div>
            <div className={styles.card__stat}>
              <span className={styles.card__stat_num}>{stat}</span>
              <span className={styles.card__stat_label}>{statLabel}</span>
            </div>
            <h3 className={styles.card__title}>{title}</h3>
            <p className={styles.card__body}>{body}</p>
            <div className={styles.card__tag}>{tag}</div>
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default Problem;
