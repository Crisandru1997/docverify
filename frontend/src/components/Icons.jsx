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
