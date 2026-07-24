import { INTEGRATIONS } from '../../constants/integrations';
import styles from './Integrations.module.css';

/**
 * Integrations — scrolling belt of tool logos.
 * Driven by the INTEGRATIONS constant; no JSX changes needed to add a tool.
 */
const Integrations = () => (
  <section
    id="integrations"
    className={styles.integrations}
    aria-labelledby="integrations-heading"
  >
    <h2 id="integrations-heading" className={styles.integrations__label}>
      Integrates seamlessly with your tools
    </h2>

    <div className={styles.integrations__belt} role="list">
      {INTEGRATIONS.map(({ id, name, viewBox, path }) => (
        <div key={id} className={styles.integrations__item} role="listitem" title={name}>
          <svg
            width="32" height="32"
            viewBox={viewBox}
            fill="currentColor"
            aria-label={name}
          >
            <path d={path} />
          </svg>
          <span className={styles.integrations__name}>{name}</span>
        </div>
      ))}
    </div>
  </section>
);

export default Integrations;
