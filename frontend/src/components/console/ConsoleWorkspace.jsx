import { useState, useRef, useEffect } from 'react';
import { ACTIVE_THREAD } from '../../constants/console';
import styles from './ConsoleWorkspace.module.css';
import MarkdownRenderer from '../ui/MarkdownRenderer';
import ThinkingIndicator from '../ui/ThinkingIndicator';
import ContentSpinner from '../ui/ContentSpinner';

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
const OrbisIcon = () => (
  <svg width="20" height="20" viewBox="0 0 120 120" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="cw-grad" x1="-60" y1="60" x2="60" y2="-60" gradientUnits="userSpaceOnUse">
        <stop offset="0%"   stopColor="#4285F4" />
        <stop offset="50%"  stopColor="#9B72CB" />
        <stop offset="100%" stopColor="#D91480" />
      </linearGradient>
    </defs>
    <g transform="translate(60,60) rotate(-25)" fill="none">
      <g transform="scale(1,0.25)">
        <path d="M -54,0 A 54,54 0 0,1 54,0" stroke="url(#cw-grad)" strokeWidth="4" />
        <path d="M -40,0 A 40,40 0 0,1 40,0" stroke="url(#cw-grad)" strokeWidth="12" />
      </g>
      <circle cx="0" cy="0" r="26" fill="url(#cw-grad)" />
      <g transform="scale(1,0.25)">
        <path d="M -40,0 A 40,40 0 0,0 40,0" stroke="url(#cw-grad)" strokeWidth="12" />
        <path d="M -54,0 A 54,54 0 0,0 54,0" stroke="url(#cw-grad)" strokeWidth="4" />
      </g>
    </g>
  </svg>
);

/* ---- Sub-components ---- */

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

/** User message bubble */
const UserMessage = ({ message }) => (
  <div className={styles.user_msg}>
    <p className={styles.user_msg__text}>{message.content || message.text}</p>
    <span className={styles.msg__time}>{formattedTime(message.timestamp || message.time)}</span>
  </div>
);

/** Renders rich text segments (plain text, bold, code) */
const RichSegments = ({ segments, className = '' }) => (
  <p className={`${styles.rich_text} ${className}`}>
    {segments.map((seg, i) => {
      if (seg.type === 'bold') return <strong key={i}>{seg.content}</strong>;
      if (seg.type === 'code') return <code key={i} className={styles.inline_code}>{seg.content}</code>;
      return <span key={i}>{seg.content}</span>;
    })}
  </p>
);

/** Source chip pill */
const SourceChip = ({ source }) => (
  <span
    className={styles.source_chip}
    style={{ color: source.color, backgroundColor: source.bg, borderColor: source.border }}
  >
    {source.label}
  </span>
);

/** AI assistant message bubble */
const AssistantMessage = ({ message }) => (
  <div className={styles.assistant_msg}>
    <div className={styles.assistant_msg__body}>
      <div className={styles.assistant_msg__bubble}>
        {message.content ? (
          <MarkdownRenderer content={message.content} />
        ) : message.segments ? (
          <RichSegments segments={message.segments} />
        ) : null}

        {/* Code block */}
        {message.codeBlock && (
          <pre className={styles.code_block}><code>{message.codeBlock}</code></pre>
        )}

        {/* Follow-up text */}
        {message.followUp && (
          <RichSegments segments={message.followUp} className={styles.rich_text__mt} />
        )}

        {/* Source chips */}
        {message.sources?.length > 0 && (
          <div className={styles.sources} aria-label="Sources">
            {message.sources.map((src) => (
              <SourceChip key={src.label} source={src} />
            ))}
          </div>
        )}
      </div>
      <span className={styles.msg__time}>{formattedTime(message.timestamp || message.time)}</span>
    </div>
  </div>
);

/** Intro Screen when no journey is selected */
const IntroScreen = () => (
  <div className={styles.intro_container}>
    <div className={styles.intro_card}>
      <h1 className={styles.intro__title}>Welcome to Project Orbis</h1>
      <p className={styles.intro__subtitle}>
        Project Orbis brings together everything you need to get work done—knowledge, tasks, resources, and AI assistance—in one place.
      </p>
      
      <div className={styles.intro__features}>
        <h2 className={styles.intro__features_title}>How it works</h2>
        
        <div className={styles.feature}>
          <div className={styles.feature__num}>1</div>
          <div className={styles.feature__text}>
            <h3>Open a Journey</h3>
            <p>Select a Journey assigned to you, such as Onboarding, Compliance, or a Project to get started.</p>
          </div>
        </div>

        <div className={styles.feature}>
          <div className={styles.feature__num}>2</div>
          <div className={styles.feature__text}>
            <h3>Ask AI anything</h3>
            <p>Need help? Ask questions to instantly find documents, understand concepts, summarize information, or get guidance on your next action.</p>
          </div>
        </div>

        <div className={styles.feature}>
          <div className={styles.feature__num}>3</div>
          <div className={styles.feature__text}>
            <h3>Complete your tasks</h3>
            <p>Track your progress, finish assigned activities, and follow recommended next steps.</p>
          </div>
        </div>

        <div className={styles.feature}>
          <div className={styles.feature__num}>4</div>
          <div className={styles.feature__text}>
            <h3>Stay up to date</h3>
            <p>Your Journeys evolve with you. New tasks, documents, training, and updates are automatically added so you always have the latest information at your fingertips.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
);


/**
 * ConsoleWorkspace — the main chat area of the Console page.
 *
 * Contains:
 * - "WORKSPACE CONSOLE" header
 * - Scrollable chat feed
 * - Fixed chat input bar at bottom
 */
const ConsoleWorkspace = ({ selectedChat, onSendMessage, isStreaming, isLoadingContent }) => {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const feedRef = useRef(null);

  // Sync messages when selectedChat changes
  useEffect(() => {
    if (selectedChat) {
      setMessages(selectedChat.messages || []);
    } else {
      setMessages([]);
    }
  }, [selectedChat]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    const text = input.trim();
    if (!text) return;
    if (onSendMessage) {
      onSendMessage(selectedChat.id, text);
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

  return (
    <div className={styles.workspace}>
      {/* Background: gradient orbs */}
      <div className={styles.orb_left}  aria-hidden="true" />
      <div className={styles.orb_right} aria-hidden="true" />
      <div className={styles.orb_mid}   aria-hidden="true" />

      {/* Background: dot grid */}
      <div className={styles.dot_grid} aria-hidden="true">
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="console-dot-grid" width="32" height="32" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1.5" fill="rgba(0,0,0,0.05)" />
            </pattern>
            <radialGradient id="console-fade-grad" cx="50%" cy="50%" r="50%">
              <stop offset="0%"   stopColor="white" stopOpacity="1" />
              <stop offset="35%"  stopColor="white" stopOpacity="1" />
              <stop offset="80%"  stopColor="white" stopOpacity="0" />
            </radialGradient>
            <mask id="console-fade-mask">
              <rect width="100%" height="100%" fill="url(#console-fade-grad)" />
            </mask>
          </defs>
          <rect width="100%" height="100%" fill="url(#console-dot-grid)" mask="url(#console-fade-mask)" />
        </svg>
      </div>

      {/* Content above backgrounds */}
      <div className={styles.workspace__inner}>
        {!selectedChat ? (
          <IntroScreen />
        ) : (
          <>
            {/* Header */}
            <header className={styles.header}>
              <span className={styles.header__label}>Workspace Console</span>
            </header>
            <div className={styles.header__divider} role="separator" />

            {/* Chat feed */}
            {isLoadingContent ? (
              <ContentSpinner text="Loading conversation..." />
            ) : (
              <div
                className={styles.feed}
                ref={feedRef}
                role="log"
                aria-live="polite"
                aria-label="Chat messages"
              >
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
          </>
        )}
      </div>
    </div>
  );
};

export default ConsoleWorkspace;
