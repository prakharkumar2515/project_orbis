import styles from './DemoVideo.module.css';

/**
 * DemoVideo — full-width product demo placeholder.
 * Shows a centered play button over a frosted glass card.
 */
const DemoVideo = () => (
  <section className={styles.demo} aria-label="Product demo">
    <div className={styles.demo__frame}>
      {/* Radial gradient overlay */}
      <div className={styles.demo__overlay} aria-hidden="true" />

      {/* Play button */}
      <button className={styles.demo__play} aria-label="Play product demo video">
        <svg
          width="32" height="32"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <polygon points="5 3 19 12 5 21 5 3" />
        </svg>
      </button>

      {/* Mock UI preview text (removed in production with a real video) */}
      <p className={styles.demo__hint}>Product Demo</p>
    </div>
  </section>
);

export default DemoVideo;
