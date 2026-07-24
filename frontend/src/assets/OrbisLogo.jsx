/**
 * OrbisLogo — the SVG planet/orbit icon as a reusable React component.
 * Accepts `size` (px number) and `id` (unique gradient ID for the page).
 */
const OrbisLogo = ({ size = 32, id = 'orbis-logo' }) => {
  const gradientId = `rainbow-grad-${id}`;

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <linearGradient
          id={gradientId}
          x1="-60" y1="60"
          x2="60"  y2="-60"
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0%"   stopColor="#4285F4" />
          <stop offset="25%"  stopColor="#9B72CB" />
          <stop offset="50%"  stopColor="#D91480" />
          <stop offset="75%"  stopColor="#EA4335" />
          <stop offset="100%" stopColor="#F2A900" />
        </linearGradient>
      </defs>
      <g transform="translate(60, 60) rotate(-25)" fill="none">
        {/* Top ring arcs */}
        <g transform="scale(1, 0.25)">
          <path d="M -54,0 A 54,54 0 0,1 54,0" stroke={`url(#${gradientId})`} strokeWidth="4" />
          <path d="M -40,0 A 40,40 0 0,1 40,0" stroke={`url(#${gradientId})`} strokeWidth="12" />
        </g>
        {/* Central planet */}
        <circle cx="0" cy="0" r="26" fill={`url(#${gradientId})`} />
        {/* Bottom ring arcs */}
        <g transform="scale(1, 0.25)">
          <path d="M -40,0 A 40,40 0 0,0 40,0" stroke={`url(#${gradientId})`} strokeWidth="12" />
          <path d="M -54,0 A 54,54 0 0,0 54,0" stroke={`url(#${gradientId})`} strokeWidth="4" />
        </g>
      </g>
    </svg>
  );
};

export default OrbisLogo;
