/**
 * Static data for the Journey Tasks view.
 */
export const JOURNEY_TASKS = [
  {
    id: 't-1',
    title: 'Review System Architecture',
    status: 'completed', // completed, active, pending
  },
  {
    id: 't-2',
    title: 'Setup Local Environment',
    status: 'completed',
  },
  {
    id: 't-3',
    title: 'Connect Database Credentials',
    status: 'active',
  },
  {
    id: 't-4',
    title: 'Deploy First Microservice',
    status: 'pending',
  },
  {
    id: 't-5',
    title: 'Security Compliance Training',
    status: 'pending',
  },
];

export const ACTIVE_TASK_DETAILS = {
  id: 't-3',
  title: 'Connect Database Credentials',
  description: 'Obtain the read-only credentials for the staging KùzuDB instance and configure your local environment variables. Ensure you are connected to the corporate VPN.',
  resources: [
    { label: 'Notion: DB Setup Guide', url: '#' },
    { label: 'Vault: Credentials', url: '#' },
  ],
  messages: [
    {
      id: 'm-1',
      role: 'assistant',
      time: '10:00 AM',
      segments: [
        { type: 'text', content: 'Hi Prakhar! I see you are working on ' },
        { type: 'bold', content: 'Connect Database Credentials' },
        { type: 'text', content: '. Let me know if you need help finding the Vault paths or setting up your .env file.' },
      ],
    }
  ]
};
