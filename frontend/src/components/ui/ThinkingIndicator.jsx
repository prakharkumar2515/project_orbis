import { useState, useEffect } from 'react';
import styles from './ThinkingIndicator.module.css';

/**
 * ThinkingIndicator — Displays an animated status label ("Thinking ..." -> "Analyzing ...")
 * positioned just above the text input box on the left side while streaming backend response.
 */
const ThinkingIndicator = ({ isStreaming }) => {
  const [statusText, setStatusText] = useState('Thinking ...');

  useEffect(() => {
    if (!isStreaming) {
      setStatusText('Thinking ...');
      return;
    }

    const timer = setTimeout(() => {
      setStatusText('Analyzing ...');
    }, 2200);

    return () => clearTimeout(timer);
  }, [isStreaming]);

  if (!isStreaming) return null;

  return (
    <div className={styles.indicator} role="status" aria-live="polite">
      <span className={styles.dot} aria-hidden="true" />
      <span className={styles.text}>{statusText}</span>
    </div>
  );
};

export default ThinkingIndicator;
