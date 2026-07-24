import { USE_CASES } from '../../constants/useCases';
import Badge from '../ui/Badge';
import DemoCard from './DemoCard';
import styles from './UseCases.module.css';

const CheckIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" style={{ color: 'var(--color-text-success)', flexShrink: 0 }}>
    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
    <polyline points="22 4 12 14.01 9 11.01" />
  </svg>
);

/**
 * UseCaseCard — one alternating two-column row (text + demo).
 */
const UseCaseCard = ({ useCase }) => {
  const { label, headline, body, bullets, demo, reverse } = useCase;

  return (
    <div className={`${styles.card} ${reverse ? styles['card--reverse'] : ''}`}>
      {/* Text column */}
      <div className={styles.card__text}>
        <Badge>{label}</Badge>
        <h3 className={styles.card__heading}>{headline}</h3>
        <p className={styles.card__body}>{body}</p>

        <ul className={styles.card__bullets} aria-label={`${label} data sources`}>
          {bullets.map(({ source, detail }) => (
            <li key={source} className={styles.card__bullet}>
              <CheckIcon />
              <span>
                <strong>{source}:</strong> {detail}
              </span>
            </li>
          ))}
        </ul>
      </div>

      {/* Demo column */}
      <DemoCard demo={demo} />
    </div>
  );
};

/**
 * UseCases — "How teams use Orbis" section.
 * Alternating bento cards driven by USE_CASES constant.
 */
const UseCases = () => (
  <section
    id="use-cases"
    className={styles.section}
    aria-labelledby="usecases-heading"
  >
    <div className={styles.section__header}>
      <h2 id="usecases-heading" className={styles.section__title}>
        How teams use Orbis
      </h2>
      <p className={styles.section__sub}>
        Drive direct bottom-line impact and accelerate growth by removing everyday operational friction.
      </p>
    </div>

    <div className={styles.section__cards}>
      {USE_CASES.map((useCase) => (
        <UseCaseCard key={useCase.id} useCase={useCase} />
      ))}
    </div>
  </section>
);

export default UseCases;
