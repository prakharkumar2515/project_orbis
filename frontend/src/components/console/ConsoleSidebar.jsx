import { useState } from 'react';
import { CHAT_HISTORY, ACTIVE_THREAD, JOURNEYS } from '../../constants/console';
import OrbisLogo from '../../assets/OrbisLogo';
import styles from './ConsoleSidebar.module.css';

/* ---- Icon atoms ---- */
const ChevronRight = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M9 18l6-6-6-6" /></svg>
);
const ChevronDown = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9" /></svg>
);
const PlusIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" /></svg>
);
const CheckIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12" /></svg>
);
const CircleIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden="true"><circle cx="12" cy="12" r="10" /></svg>
);
const DotsIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="1" /><circle cx="12" cy="5" r="1" /><circle cx="12" cy="19" r="1" /></svg>
);
const BlockedIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" /></svg>
);
const ArchiveIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polyline points="21 8 21 21 3 21 3 8" /><rect x="1" y="3" width="22" height="5" /><line x1="10" y1="12" x2="14" y2="12" /></svg>
);
const TrashIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <polyline points="3 6 5 6 21 6" />
    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
    <line x1="10" y1="11" x2="10" y2="17" />
    <line x1="14" y1="11" x2="14" y2="17" />
  </svg>
);

/**
 * ConsoleSidebar — the left navigation panel of the Console page.
 *
 * Contains:
 * - Logo & wordmark
 * - Active Journey dropdown
 * - Chat History / Journey Tasks toggle
 * - New Chat button
 * - Grouped chat history list
 */
const ConsoleSidebar = ({
  activeTab,
  onTabChange,
  journeys,
  selectedJourneyId,
  onSelectJourney,
  selectedChatId,
  onSelectChat,
  selectedTaskId,
  onSelectTask,
  onArchiveTask,
  chats,
  tasks,
  onNewChat,
  onDeleteChat,
}) => {
  const [journeyOpen, setJourneyOpen] = useState(false);

  const selectedJourney = journeys.find((j) => j.id === selectedJourneyId);
  const selectedJourneyName = selectedJourneyId === 'my_space'
    ? 'My Space'
    : (selectedJourney ? selectedJourney.name : 'Select Journey');

  const incompleteCount = (tasks || []).filter(t => t.status !== 'Completed').length;

  const userStr = localStorage.getItem('orbis_user');
  let user = { name: 'Prakhar Kumar', role: 'Enterprise Admin' };
  if (userStr) {
    try {
      user = JSON.parse(userStr);
    } catch (e) { }
  }
  const initials = user.name
    ? user.name.split(' ').map((n) => n[0]).join('').toUpperCase()
    : 'PK';

  return (
    <aside className={styles.sidebar} aria-label="Navigation">

      {/* ── Logo header ── */}
      <div className={styles.sidebar__header}>
        <div className={styles.sidebar__brand}>
          <OrbisLogo size={32} id="console-sidebar" />
          <span className={styles.sidebar__wordmark}>Orbis</span>
        </div>
      </div>

      {/* ── Scrollable body ── */}
      <div className={styles.sidebar__body}>

        {/* Journey dropdown */}
        <div className={styles.section}>
          <p className={styles.section__label}>Active Journey</p>
          <div className={styles.journey_wrap}>
            <button
              className={styles.journey_btn}
              onClick={() => setJourneyOpen((o) => !o)}
              aria-expanded={journeyOpen}
              aria-haspopup="listbox"
            >
              <span className={styles.journey_btn__left}>
                <span className={styles.journey_btn__icon}><ChevronRight /></span>
                <span className={styles.journey_btn__label}>{selectedJourneyName}</span>
              </span>
              <ChevronDown />
            </button>
            {journeyOpen && (
              <ul className={styles.journey_dropdown} role="listbox" aria-label="Select journey">
                <li role="option" aria-selected={selectedJourneyId === 'my_space'}>
                  <button
                    className={`${styles.journey_option} ${selectedJourneyId === 'my_space' ? styles['journey_option--active'] : ''}`}
                    onClick={() => { onSelectJourney('my_space'); setJourneyOpen(false); }}
                  >
                    My Space
                  </button>
                </li>
                {journeys.map((j) => (
                  <li key={j.id} role="option" aria-selected={j.id === selectedJourneyId}>
                    <button
                      className={`${styles.journey_option} ${j.id === selectedJourneyId ? styles['journey_option--active'] : ''}`}
                      onClick={() => { onSelectJourney(j.id); setJourneyOpen(false); }}
                    >
                      {j.name}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {/* Chat / Tasks toggle */}
        <div className={styles.toggle} role="tablist" aria-label="View mode">
          <button
            role="tab"
            aria-selected={activeTab === 'chat'}
            className={`${styles.toggle__btn} ${activeTab === 'chat' ? styles['toggle__btn--active'] : ''}`}
            onClick={() => onTabChange('chat')}
          >
            Chat
            {chats.length > 0 && (
              <span className={styles.badge}>{chats.length}</span>
            )}
          </button>
          <button
            role="tab"
            aria-selected={activeTab === 'tasks'}
            className={`${styles.toggle__btn} ${activeTab === 'tasks' ? styles['toggle__btn--active'] : ''}`}
            onClick={() => onTabChange('tasks')}
          >
            Task
            {incompleteCount > 0 && (
              <span className={styles.badge}>{incompleteCount}</span>
            )}
          </button>
        </div>

        {/* New Chat button (hidden in tasks view) */}
        {activeTab === 'chat' && (
          <button className={styles.new_chat} aria-label="Start a new chat" onClick={onNewChat}>
            <PlusIcon />
            <span>New Chat</span>
          </button>
        )}

        <div className={styles.divider} role="separator" />

        {/* Dynamic list: Chat History or Journey Tasks */}
        <nav className={styles.history} aria-label={activeTab === 'chat' ? "Chat" : "Task"}>
          {activeTab === 'chat' ? (
            <div className={styles.history__group}>
              <p className={styles.history__group_label}>Chats</p>
              {chats.map((chat) => (
                <div key={chat.id} className={styles.chat_item_container}>
                  <button
                    className={`${styles.history__item} ${chat.id === selectedChatId ? styles['history__item--active'] : ''}`}
                    title={chat.title}
                    onClick={() => onSelectChat(chat.id)}
                    aria-current={chat.id === selectedChatId ? 'page' : undefined}
                  >
                    <span className={styles.history__item_text}>{chat.title}</span>
                  </button>
                  <button
                    className={styles.delete_chat_btn}
                    onClick={(e) => {
                      e.stopPropagation();
                      if (onDeleteChat) onDeleteChat(chat.id);
                    }}
                    title="Delete Chat"
                    aria-label={`Delete chat ${chat.title}`}
                  >
                    <TrashIcon />
                  </button>
                </div>
              ))}
            </div>
          ) : (
            <div className={styles.history__group}>
              <p className={styles.history__group_label}>Tasks</p>
              {tasks.map((task) => {
                let statusClass = 'pending';
                if (task.status === 'Completed') statusClass = 'completed';
                else if (task.status === 'In Progress') statusClass = 'active';
                else if (task.status === 'Blocked') statusClass = 'blocked';

                const isCompleted = task.status === 'Completed';
                const isBlocked = task.status === 'Blocked';

                return (
                  <div key={task.id} className={styles.task_item_container}>
                    <button
                      className={`${styles.history__item} ${task.id === selectedTaskId ? styles['history__item--active'] : ''}`}
                      title={task.title}
                      onClick={() => onSelectTask(task.id)}
                      aria-current={task.id === selectedTaskId ? 'page' : undefined}
                    >
                      <span className={`${styles.task_icon} ${styles[`task_icon--${statusClass}`]}`}>
                        {isCompleted ? <CheckIcon /> : (isBlocked ? <BlockedIcon /> : <CircleIcon />)}
                      </span>
                      <span className={`${styles.history__item_text} ${isCompleted ? styles['task_text--completed'] : ''} ${isBlocked ? styles['task_text--blocked'] : ''}`}>
                        {task.title}
                      </span>
                    </button>
                    {isCompleted && (
                      <button
                        className={styles.archive_btn}
                        onClick={(e) => {
                          e.stopPropagation();
                          onArchiveTask(task.id);
                        }}
                        title="Archive Task"
                      >
                        <ArchiveIcon />
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </nav>
      </div>

      {/* ── User profile footer ── */}
      <div className={styles.sidebar__footer}>
        <div className={styles.user}>
          <div className={styles.user__avatar} aria-hidden="true">{initials}</div>
          <div className={styles.user__info}>
            <span className={styles.user__name}>{user.name}</span>
            <span className={styles.user__role}>{user.role}</span>
          </div>
        </div>
        <button className={styles.user__menu} aria-label="User menu">
          <DotsIcon />
        </button>
      </div>

    </aside>
  );
};

export default ConsoleSidebar;
