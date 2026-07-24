import styles from './Button.module.css';

/**
 * Button — primary atom component.
 *
 * @param {'primary' | 'secondary'} variant
 * @param {'sm' | 'md' | 'lg'} size
 * @param {React.ReactNode} icon     - optional leading icon
 * @param {React.ReactNode} children
 */
const Button = ({
  variant = 'primary',
  size = 'md',
  icon,
  children,
  className = '',
  ...props
}) => {
  const classes = [
    styles.btn,
    styles[`btn--${variant}`],
    styles[`btn--${size}`],
    className,
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <button className={classes} {...props}>
      {icon && <span className={styles.btn__icon} aria-hidden="true">{icon}</span>}
      <span>{children}</span>
    </button>
  );
};

export default Button;
