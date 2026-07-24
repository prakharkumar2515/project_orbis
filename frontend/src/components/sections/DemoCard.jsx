import styles from './DemoCard.module.css';

/**
 * DemoCard — the product UI mockup shown alongside each use case.
 * Renders a search query + AI answer + source chips.
 */
const DemoCard = ({ demo }) => {
  const { query, answer, sources } = demo;

  return (
    <div className={styles.card} aria-label="Product UI mockup">
      {/* Query bar */}
      <div className={styles.card__query}>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={styles.card__search_icon} aria-hidden="true">
          <circle cx="11" cy="11" r="8" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <span className={styles.card__query_text}>{query}</span>
      </div>

      {/* AI answer */}
      <div className={styles.card__answer}>
        {answer.map((segment, i) => {
          if (segment.highlight) {
            return (
              <mark key={i} className={styles.card__highlight}>
                {segment.text}
              </mark>
            );
          }
          if (segment.code) {
            return <code key={i} className={styles.card__code}>{segment.text}</code>;
          }
          return <span key={i}>{segment.text}</span>;
        })}
      </div>

      {/* Source chips */}
      {sources?.length > 0 && (
        <div className={styles.card__sources} aria-label="Sources">
          {sources.map(({ label, color }) => (
            <span key={label} className={styles.card__chip}>
              <span
                className={styles.card__chip_dot}
                style={{ backgroundColor: color }}
                aria-hidden="true"
              />
              {label}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};

export default DemoCard;
