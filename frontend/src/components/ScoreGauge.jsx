export default function ScoreGauge({ score }) {
  const r = 52;
  const circ = 2 * Math.PI * r;
  const arc = (score / 100) * circ;
  const color = score >= 75
    ? 'oklch(68% 0.18 145)'
    : score >= 50
    ? 'oklch(72% 0.16 70)'
    : 'oklch(62% 0.20 25)';

  return (
    <svg width="144" height="144" viewBox="0 0 144 144">
      <circle cx="72" cy="72" r={r} fill="none" stroke="oklch(21% 0.020 255)" strokeWidth="9"/>
      <circle cx="72" cy="72" r={r} fill="none" stroke={color} strokeWidth="9"
        strokeDasharray={`${arc} ${circ}`} strokeLinecap="round"
        transform="rotate(-90 72 72)"
        style={{ transition: 'stroke-dasharray 1.3s cubic-bezier(0.4,0,0.2,1)' }}/>
      <text x="72" y="63" textAnchor="middle" fill="white" fontSize="28" fontWeight="700"
        fontFamily="Inter, system-ui, sans-serif" letterSpacing="-1">{score}</text>
      <text x="72" y="80" textAnchor="middle" fill="oklch(52% 0.014 250)"
        fontSize="10" fontWeight="600" fontFamily="JetBrains Mono, monospace" letterSpacing="3">CONFIANZA</text>
    </svg>
  );
}
