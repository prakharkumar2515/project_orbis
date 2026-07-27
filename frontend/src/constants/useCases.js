/**
 * Use case data for the "How teams use Orbis" section.
 * Each entry describes a bento card (label, headline, body, bullets, demoCard).
 */
export const USE_CASES = [
  {
    id: 'onboarding',
    label: 'New Employee Onboarding',
    headline: 'Slash onboarding ramp costs by 80%.',
    body: 'Onboarding is a universal friction point. Instead of asking teammates 50 questions, new hires use Company Brain to instantly get up to speed without breaking down data silos.',
    bullets: [
      { source: 'Notion/Wiki', detail: 'Steps for local dev setup.' },
      { source: 'Jira/Linear', detail: 'Active blockers & roadmap.' },
      { source: 'Slack',       detail: 'Recent threads on design leadership.' },
    ],
    demo: {
      query: 'What is the status of Project Helios?',
      answer: [
        { text: 'Project Helios is currently in ' },
        { text: 'Alpha phase [1]', highlight: true },
        { text: '. To set up your dev environment, run ' },
        { text: 'make install', code: true },
        { text: ' [2]. The lead designer is Alex M [3].' },
      ],
      sources: [
        { label: '[1] Jira',   color: '#0052cc' },
        { label: '[2] Notion', color: '#000000' },
        { label: '[3] Slack',  color: '#e81e61' },
      ],
    },
    reverse: false,
  },
  {
    id: 'sales',
    label: 'Sales Enablement',
    headline: 'Accelerate pipeline and close deals 30% faster.',
    body: 'Instead of waiting 48 hours for security or legal review, sales teams can answer complex RFP questions instantly by retrieving contracts and technical whitepapers in real-time.',
    bullets: [
      { source: 'Google Drive',  detail: 'Security Whitepaper PDF.' },
      { source: 'Salesforce',    detail: 'Signed PDF contracts.' },
      { source: 'Slack/Email',   detail: 'VP approvals & custom configs.' },
    ],
    demo: {
      query: 'Do we support SOC2 compliance for Acme?',
      answer: [
        { text: 'Yes — Orbis is ' },
        { text: 'SOC 2 Type II certified [1]', highlight: true },
        { text: '. I\'ve generated a draft response email with our security whitepaper [2] attached.' },
      ],
      sources: [
        { label: '[1] Drive',       color: '#0f9d58' },
        { label: '[2] Salesforce',  color: '#00a1e0' },
      ],
    },
    reverse: true,
  },
  {
    id: 'incident',
    label: 'Incident Response',
    headline: 'Slash downtime costs and resolve incidents instantly.',
    body: 'Surface-link past incident reports, PRs, and Slack conversations to active outages in real-time. Preserve tribal knowledge that would otherwise be lost.',
    bullets: [
      { source: 'GitHub', detail: 'PRs with similar memory leak issues.' },
      { source: 'Notion', detail: 'Post-mortem root cause documents.' },
      { source: 'Slack',  detail: 'Quick terminal commands to resolve.' },
    ],
    demo: {
      query: 'Alert: Database connection pool timeout',
      answer: [
        { text: 'System: Found related issue from 6 months ago. Root cause identified in ' },
        { text: 'Notion Post-mortem [1]', highlight: true },
        { text: '. Run the following command to reset pool: ' },
        { text: 'psql -U admin -c "SELECT pg_terminate_backend(pid);"', code: true },
      ],
      sources: [
        { label: '[1] Notion', color: '#000000' },
      ],
    },
    reverse: false,
  },
];
