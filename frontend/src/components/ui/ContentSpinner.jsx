import styles from './ContentSpinner.module.css';

/**
 * ContentSpinner — Displays a smooth centered loading spinner and descriptive text
 * when fetching task details, chat messages, or workspace data for the first time.
 */
const ContentSpinner = ({ text = "Loading content..." }) => {
  return (
    <div className={styles.container} role="status" aria-live="polite">
      <div className={styles.spinner} />
      <span className={styles.text}>{text}</span>
    </div>
  );
};

export default ContentSpinner;
