import { useState, useRef, useEffect } from 'react';
import styles from './JourneyWorkspace.module.css';
import MarkdownRenderer from '../ui/MarkdownRenderer';
import ThinkingIndicator from '../ui/ThinkingIndicator';
import ContentSpinner from '../ui/ContentSpinner';

const formattedTime = (isoString) => {
  if (!isoString) return '';
  try {
    const d = new Date(isoString);
    if (isNaN(d.getTime())) return isoString;

    const today = new Date();
    const isToday = d.getDate() === today.getDate() &&
      d.getMonth() === today.getMonth() &&
      d.getFullYear() === today.getFullYear();

    if (isToday) {
      const timeStr = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: true });
      return `Today, ${timeStr}`;
    } else {
      const weekday = d.toLocaleDateString([], { weekday: 'long' });
      const day = d.getDate();
      const month = d.toLocaleDateString([], { month: 'long' });
      const year = d.getFullYear();
      return `${weekday}, ${day} ${month} ${year}`;
    }
  } catch (e) {
    return isoString;
  }
};

/* ---- Icon atoms ---- */
const AttachIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" /></svg>
);
const MicIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" /><path d="M19 10v2a7 7 0 0 1-14 0v-2" /><line x1="12" y1="19" x2="12" y2="23" /><line x1="8" y1="23" x2="16" y2="23" /></svg>
);
const SendIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><line x1="22" y1="2" x2="11" y2="13" /><polygon points="22 2 15 22 11 13 2 9 22 2" /></svg>
);
const CheckIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12" /></svg>
);
const BlockedIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" /></svg>
);
const LinkIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71" /><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" /></svg>
);
const OrbisIcon = () => (
  <svg width="20" height="20" viewBox="0 0 120 120" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="jw-grad" x1="-60" y1="60" x2="60" y2="-60" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#4285F4" />
        <stop offset="50%" stopColor="#9B72CB" />
        <stop offset="100%" stopColor="#D91480" />
      </linearGradient>
    </defs>
    <g transform="translate(60,60) rotate(-25)" fill="none">
      <g transform="scale(1,0.25)">
        <path d="M -54,0 A 54,54 0 0,1 54,0" stroke="url(#jw-grad)" strokeWidth="4" />
        <path d="M -40,0 A 40,40 0 0,1 40,0" stroke="url(#jw-grad)" strokeWidth="12" />
      </g>
      <circle cx="0" cy="0" r="26" fill="url(#jw-grad)" />
      <g transform="scale(1,0.25)">
        <path d="M -40,0 A 40,40 0 0,0 40,0" stroke="url(#jw-grad)" strokeWidth="12" />
        <path d="M -54,0 A 54,54 0 0,0 54,0" stroke="url(#jw-grad)" strokeWidth="4" />
      </g>
    </g>
  </svg>
);

/* ---- Sub-components ---- */

const UserMessage = ({ message }) => (
  <div className={styles.user_msg}>
    <p className={styles.user_msg__text}>{message.content}</p>
    <span className={styles.msg__time}>{formattedTime(message.timestamp || message.time)}</span>
  </div>
);

const RichSegments = ({ segments, className = '' }) => (
  <p className={`${styles.rich_text} ${className}`}>
    {segments.map((seg, i) => {
      if (seg.type === 'bold') return <strong key={i}>{seg.content}</strong>;
      if (seg.type === 'code') return <code key={i} className={styles.inline_code}>{seg.content}</code>;
      return <span key={i}>{seg.content}</span>;
    })}
  </p>
);

const AssistantMessage = ({ message }) => (
  <div className={styles.assistant_msg}>
    <div className={styles.assistant_msg__body}>
      <div className={styles.assistant_msg__bubble}>
        {message.content ? (
          <MarkdownRenderer content={message.content} />
        ) : message.segments ? (
          <RichSegments segments={message.segments} />
        ) : null}
      </div>
      <span className={styles.msg__time}>{formattedTime(message.timestamp || message.time)}</span>
    </div>
  </div>
);

/**
 * JourneyWorkspace — The task execution workspace.
 * Mirrors ConsoleWorkspace visually, but has the task header, description,
 * and CTA buttons deeply integrated into the chat feed.
 */
const JourneyWorkspace = ({ selectedTask, onSendMessage, isStreaming, isLoadingContent }) => {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const feedRef = useRef(null);

  useEffect(() => {
    console.log("selectedTask in JourneyWorkspace:", selectedTask);
    if (selectedTask) {
      setMessages(selectedTask.taskChat?.messages || []);
    }
  }, [selectedTask]);

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    const text = input.trim();
    if (!text) return;
    if (onSendMessage) {
      onSendMessage(selectedTask.taskChat?.chatId || '', text, selectedTask.id);
    } else {
      const newMsg = {
        id: `m-${Date.now()}`,
        role: 'user',
        content: text,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, newMsg]);
    }
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  if (!selectedTask) {
    return (
      <div className={styles.workspace}>
        <div className={styles.workspace__inner} style={{ justifyContent: 'center', alignItems: 'center' }}>
          <p style={{ color: 'var(--color-text-muted)' }}>No task selected.</p>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.workspace}>
      {/* Background: gradient orbs */}
      <div className={styles.orb_left} aria-hidden="true" />
      <div className={styles.orb_right} aria-hidden="true" />
      <div className={styles.orb_mid} aria-hidden="true" />

      {/* Background: dot grid */}
      <div className={styles.dot_grid} aria-hidden="true">
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="journey-dot-grid" width="32" height="32" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1.5" fill="rgba(0,0,0,0.05)" />
            </pattern>
            <radialGradient id="journey-fade-grad" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="white" stopOpacity="1" />
              <stop offset="35%" stopColor="white" stopOpacity="1" />
              <stop offset="80%" stopColor="white" stopOpacity="0" />
            </radialGradient>
            <mask id="journey-fade-mask">
              <rect width="100%" height="100%" fill="url(#journey-fade-grad)" />
            </mask>
          </defs>
          <rect width="100%" height="100%" fill="url(#journey-dot-grid)" mask="url(#journey-fade-mask)" />
        </svg>
      </div>

      <div className={styles.workspace__inner}>
        {/* Universal Top Header */}
        <header className={styles.header}>
          <span className={styles.header__label}>Workspace Console</span>
        </header>

        {/* Integrated Chat Feed & Task Details */}
        {isLoadingContent ? (
          <ContentSpinner text="Loading task details..." />
        ) : (
          <div
            className={styles.feed}
            ref={feedRef}
            role="log"
            aria-live="polite"
            aria-label="Task workspace"
          >
            {/* Integrated Task Header (Inside the feed) */}
            <div className={styles.task_header}>
              <div className={styles.task_header__title_row}>
                <h2 className={`${styles.task_header__title} ${selectedTask.status === 'Blocked' ? styles['task_header__title--blocked'] : ''}`}>
                  {selectedTask.status === 'Blocked' && (
                    <span className={styles.blocked_title_icon}><BlockedIcon /></span>
                  )}
                  <span>{selectedTask.title}</span>
                </h2>
                <div className={styles.task_header__actions}>
                  <button
                    className={styles.btn_blocked}
                    disabled={selectedTask.status === 'Completed'}
                  >
                    <BlockedIcon />
                    {selectedTask.status === 'Blocked' ? 'Unblock' : 'Mark blocked'}
                  </button>
                  <button
                    className={styles.btn_complete}
                    disabled={selectedTask.status === 'Completed' || selectedTask.status === 'Blocked'}
                  >
                    <CheckIcon />
                    {selectedTask.status === 'Completed' ? 'Completed' : 'Mark Complete'}
                  </button>
                </div>
              </div>

              <p className={styles.task_header__desc}>{selectedTask.longDescription || selectedTask.description}</p>

              {(selectedTask.relatedResources || selectedTask.resources)?.length > 0 && (
                <div className={styles.task_header__resources}>
                  {(selectedTask.relatedResources || selectedTask.resources).map(res => (
                    <a key={res.label} href={res.url} className={styles.resource_link} target="_blank" rel="noreferrer">
                      <LinkIcon />
                      {res.label}
                    </a>
                  ))}
                </div>
              )}
            </div>

            <div className={styles.header__divider} role="separator" />

            {messages.map((msg) =>
              msg.role === 'user'
                ? <UserMessage key={msg.id} message={msg} />
                : <AssistantMessage key={msg.id} message={msg} />
            )}
          </div>
        )}

        {/* Input bar section */}
        <div className={styles.input_container}>
          <ThinkingIndicator isStreaming={isStreaming} />
          <div className={styles.input_bar} role="form" aria-label="Send a message">
            <textarea
              className={styles.input_bar__textarea}
              placeholder="Ask the assistant for help..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
              aria-label="Message input"
            />
            <div className={styles.input_bar__actions}>
              <button className={styles.input_bar__icon_btn} aria-label="Attach file"><AttachIcon /></button>
              <button className={styles.input_bar__icon_btn} aria-label="Use microphone"><MicIcon /></button>
              <button
                className={styles.input_bar__send}
                onClick={handleSend}
                disabled={!input.trim()}
                aria-label="Send message"
              >
                <SendIcon />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default JourneyWorkspace;
