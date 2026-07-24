/**
 * Static data for the Console page chat history sidebar.
 * Grouped by time period exactly as in the Wonder design.
 */
export const CHAT_HISTORY = [
  {
    id: 'yesterday',
    label: 'Yesterday',
    items: [
      { id: 'ch-1', title: 'Auth Config Pool Size' },
    ],
  },
  {
    id: 'prev-7',
    label: 'Previous 7 Days',
    items: [
      { id: 'ch-2', title: 'Redis Cache Specifications' },
      { id: 'ch-3', title: 'Production Uptime SLA' },
    ],
  },
  {
    id: 'today',
    label: 'Today',
    items: [
      { id: 'ch-4', title: 'DB Connection Timeout...', active: true },
      { id: 'ch-5', title: 'Sprint 4 Schedule Review' },
    ],
  },
];

/**
 * Static messages for the active chat thread.
 * In production these would come from the API.
 */
export const ACTIVE_THREAD = [
  {
    id: 'm-1',
    role: 'user',
    text: 'Why is the database connection pool timing out in production, and what PR fixed it?',
    time: '10:42 AM',
  },
  {
    id: 'm-2',
    role: 'assistant',
    time: '10:43 AM',
    segments: [
      { type: 'text', content: 'The database connection timeout in production was caused by a ' },
      { type: 'bold', content: 'connection pool starvation issue' },
      { type: 'text', content: '. Under heavy load, connections were not being properly returned to the pool after execution, leading to exhaustions.' },
    ],
    codeBlock: 'Error: ConnectionTimeoutError: Connection pool exhausted.\nMax pool size (40) reached. Active connections: 40 (Idle: 0).',
    followUp: [
      { type: 'text', content: 'This was resolved in ' },
      { type: 'bold', content: 'PR #405 (auth-service)' },
      { type: 'text', content: ' by applying a custom connection recycler handler inside the middleware, guaranteeing that connections terminate and recycle on route disposal.' },
    ],
    sources: [
      { label: 'GitHub PR #405', color: '#10b981', bg: '#10b98114', border: '#10b98126' },
      { label: 'Slack #prod-alerts', color: '#4285f4', bg: '#4285f414', border: '#4285f426' },
      { label: 'Notion Post-mortem', color: '#f2a900', bg: '#f2a90014', border: '#f2a90026' },
    ],
  },
];

export const JOURNEYS = ['Platform Onboarding', 'Security Review', 'Team Onboarding'];
