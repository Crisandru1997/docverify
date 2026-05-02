/* Shared SVG icon library — no emojis, no external dependencies */

const S = { fill: 'none', strokeLinecap: 'round', strokeLinejoin: 'round' };

export const IcoShield = () => (
  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
    <path d="M14 3L4 7V13.5C4 19.5 8.4 25.1 14 26.5C19.6 25.1 24 19.5 24 13.5V7L14 3Z"
      fill="oklch(63% 0.22 232 / 0.12)" stroke="oklch(63% 0.22 232)" strokeWidth="1.5" strokeLinejoin="round"/>
    <path d="M10 13.5L12.5 16.5L18.5 11"
      stroke="oklch(63% 0.22 232)" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

export const IcoUpload = () => (
  <svg width="34" height="34" viewBox="0 0 34 34" fill="none">
    <path d="M17 24V13M17 13L12 18M17 13L22 18"
      stroke="oklch(63% 0.22 232)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    <path d="M9 26H25" stroke="oklch(63% 0.22 232 / 0.4)" strokeWidth="2" strokeLinecap="round"/>
    <path d="M7 17C5 17 3 15.5 3 13.5C3 11.5 5 10 7 10C7.3 7.5 9.5 5.5 12 5.5C13.2 5.5 14.2 6 15 6.7C16.2 4 19 2.5 21.8 3.4C24.6 4.3 26 7 25.5 10C27.5 10.5 29 12 29 13.5C29 15.5 27 17 25 17H7Z"
      stroke="oklch(63% 0.22 232 / 0.35)" strokeWidth="1.5"/>
  </svg>
);

export const IcoCheck = ({ s = 14 }) => (
  <svg width={s} height={s} viewBox="0 0 14 14" fill="none">
    <circle cx="7" cy="7" r="6" fill="oklch(68% 0.18 145 / 0.15)" stroke="oklch(68% 0.18 145)" strokeWidth="1"/>
    <path d="M4.5 7L6.5 9L9.5 5" stroke="oklch(68% 0.18 145)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

export const IcoWarn = ({ s = 14 }) => (
  <svg width={s} height={s} viewBox="0 0 14 14" fill="none">
    <path d="M7 1.5L13 12.5H1L7 1.5Z" fill="oklch(72% 0.16 70 / 0.15)" stroke="oklch(72% 0.16 70)" strokeWidth="1" strokeLinejoin="round"/>
    <path d="M7 6.5V9" stroke="oklch(72% 0.16 70)" strokeWidth="1.5" strokeLinecap="round"/>
    <circle cx="7" cy="11" r="0.8" fill="oklch(72% 0.16 70)"/>
  </svg>
);

export const IcoError = ({ s = 14 }) => (
  <svg width={s} height={s} viewBox="0 0 14 14" fill="none">
    <circle cx="7" cy="7" r="6" fill="oklch(62% 0.20 25 / 0.15)" stroke="oklch(62% 0.20 25)" strokeWidth="1"/>
    <path d="M4.5 4.5L9.5 9.5M9.5 4.5L4.5 9.5" stroke="oklch(62% 0.20 25)" strokeWidth="1.5" strokeLinecap="round"/>
  </svg>
);

export const IcoChevron = ({ open }) => (
  <svg width="14" height="14" viewBox="0 0 14 14" fill="none" className={`chev${open ? ' open' : ''}`}>
    <path d="M3 5.5L7 9.5L11 5.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

export const IcoBack = () => (
  <svg width="13" height="13" viewBox="0 0 13 13" fill="none">
    <path d="M8 2.5L4 6.5L8 10.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

export const IcoDownload = () => (
  <svg width="13" height="13" viewBox="0 0 13 13" fill="none">
    <path d="M6.5 2V8.5M6.5 8.5L4 6M6.5 8.5L9 6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
    <path d="M2 11H11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
  </svg>
);

export const IcoSpinning = () => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
    <circle cx="10" cy="10" r="8" stroke="oklch(21% 0.020 255)" strokeWidth="1.5"/>
    <circle cx="10" cy="10" r="8" stroke="oklch(63% 0.22 232)" strokeWidth="1.5"
      strokeDasharray="10 40" strokeLinecap="round"
      style={{ animation: 'spin 0.85s linear infinite', transformOrigin: '10px 10px' }}/>
  </svg>
);

export const IcoPending = () => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
    <circle cx="10" cy="10" r="8" stroke="oklch(28% 0.018 255)" strokeWidth="1.5"/>
  </svg>
);

/* ── Landing / detect icons (24×24, currentColor) ── */

export const IcoCalendar = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <rect x="3" y="4" width="18" height="18" rx="2"/>
    <path d="M16 2v4M8 2v4M3 10h18"/>
    <path d="M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>
  </svg>
);

export const IcoSettings = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <circle cx="12" cy="12" r="3"/>
    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
  </svg>
);

export const IcoPenTool = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <path d="M12 20h9"/>
    <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
  </svg>
);

export const IcoLayers = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <path d="M12 2L2 7l10 5 10-5-10-5z"/>
    <path d="M2 17l10 5 10-5"/>
    <path d="M2 12l10 5 10-5"/>
  </svg>
);

export const IcoClock = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <circle cx="12" cy="12" r="10"/>
    <path d="M12 6v6l4 2"/>
  </svg>
);

export const IcoCpu = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <rect x="9" y="9" width="6" height="6" rx="1"/>
    <path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>
    <rect x="4" y="4" width="16" height="16" rx="2"/>
  </svg>
);

export const IcoImage = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <rect x="3" y="3" width="18" height="18" rx="2"/>
    <circle cx="8.5" cy="8.5" r="1.5"/>
    <path d="M21 15l-5-5L5 21"/>
  </svg>
);

export const IcoLock = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <rect x="3" y="11" width="18" height="11" rx="2"/>
    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
  </svg>
);

export const IcoStar = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" stroke="none">
    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
  </svg>
);

export const IcoMockCheck = () => (
  <svg width="13" height="13" viewBox="0 0 13 13" {...S} stroke="currentColor" strokeWidth="2">
    <polyline points="2.5 6.5 5.5 9.5 10.5 4"/>
  </svg>
);

export const IcoMockWarn = () => (
  <svg width="13" height="13" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="2">
    <path d="M12 2L2 20h20L12 2z"/>
    <path d="M12 9v5M12 17.5v.5"/>
  </svg>
);

export const IcoDiff = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" {...S} stroke="currentColor" strokeWidth="1.8">
    <path d="M8 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h3"/>
    <path d="M16 3h3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-3"/>
    <line x1="12" y1="3" x2="12" y2="21"/>
  </svg>
);

export const IcoMockCrit = () => (
  <svg width="13" height="13" viewBox="0 0 13 13" {...S} stroke="currentColor" strokeWidth="2">
    <circle cx="6.5" cy="6.5" r="5"/>
    <path d="M4.5 4.5l4 4M8.5 4.5l-4 4"/>
  </svg>
);
