import { IcoBack, IcoCheck, IcoWarn, IcoError } from './Icons';

function VerdictBanner({ verdict, label, context }) {
  const map = {
    none:        { cls: 'cmp-verdict--ok',   icon: <IcoCheck s={20} /> },
    minor:       { cls: 'cmp-verdict--warn', icon: <IcoWarn  s={20} /> },
    significant: { cls: 'cmp-verdict--crit', icon: <IcoError s={20} /> },
  };
  const { cls, icon } = map[verdict] ?? map.minor;
  return (
    <div className={`cmp-verdict ${cls}`}>
      <div className="cmp-verdict-top">
        {icon}
        <span className="cmp-verdict-label">{label}</span>
      </div>
      {context && <p className="cmp-verdict-context">{context}</p>}
    </div>
  );
}

function SimilarityHero({ ratio }) {
  const pct   = Math.round(ratio * 100);
  const color = pct >= 95 ? 'var(--success)' : pct >= 80 ? 'var(--warning)' : 'var(--danger)';
  const desc  = pct === 100
    ? 'El contenido es exactamente el mismo'
    : pct >= 95
      ? 'El contenido es casi idéntico'
      : pct >= 80
        ? 'Hay diferencias menores en el contenido'
        : 'El contenido cambió de forma significativa';

  return (
    <div className="cmp-sim-hero">
      <div className="cmp-sim-hero-left">
        <span className="cmp-sim-hero-num" style={{ color }}>{pct}%</span>
        <span className="cmp-sim-hero-label">similitud de contenido</span>
      </div>
      <div className="cmp-sim-hero-right">
        <p className="cmp-sim-hero-desc">{desc}</p>
        <div className="prog-track" style={{ marginTop: '6px' }}>
          <div
            className="prog-fill"
            style={{ width: `${pct}%`, background: color, transition: 'width 0.8s ease' }}
          />
        </div>
      </div>
    </div>
  );
}

function ChangeIcon({ type }) {
  if (type === 'critical') return <IcoError s={14} />;
  if (type === 'warning')  return <IcoWarn  s={14} />;
  return <IcoCheck s={14} />;
}

function ChangeItem({ c, colorCls }) {
  const hasValues = c.v1 !== undefined && c.v2 !== undefined;
  return (
    <div className={`cmp-change-item ${colorCls}`}>
      <div className="cmp-change-head">
        <ChangeIcon type={c.type} />
        <strong className="cmp-change-field">{c.field}</strong>
      </div>
      {hasValues && (
        <div className="cmp-change-values">
          <div className="cmp-val"><span className="cmp-val-tag">V1</span><span>{c.v1}</span></div>
          <div className="cmp-val-arrow">→</div>
          <div className="cmp-val"><span className="cmp-val-tag cmp-val-tag--right">V2</span><span>{c.v2}</span></div>
        </div>
      )}
      {c.desc && <p className="cmp-change-desc">{c.desc}</p>}
      {c.human_desc && <p className="aitem-human">{c.human_desc}</p>}
    </div>
  );
}

export default function CompareResultsScreen({ comparison, onReset }) {
  const {
    verdict, verdict_label, verdict_context,
    changes, metadata_diff,
    text_similarity, file1, file2,
  } = comparison;

  const critical = changes.filter(c => c.type === 'critical');
  const warnings = changes.filter(c => c.type === 'warning');
  const ok       = changes.filter(c => c.type === 'ok');

  return (
    <div className="cmp-results-wrap fade-up">

      {/* Botón volver */}
      <button className="btn btn-ghost" onClick={onReset} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Nueva comparación
      </button>

      {/* Veredicto + contexto en lenguaje humano */}
      <VerdictBanner verdict={verdict} label={verdict_label} context={verdict_context} />

      {/* Similitud — elemento más visible */}
      <SimilarityHero ratio={text_similarity} />

      {/* Archivos comparados */}
      <div className="cmp-files-row">
        <div className="cmp-file-card">
          <div className="cmp-file-tag">Versión 1</div>
          <div className="cmp-file-name" title={file1.name}>{file1.name}</div>
          <div className="cmp-file-meta">{file1.size}</div>
          <div className="cmp-file-hash" title={file1.hash}>MD5 {file1.hash.slice(0, 12)}…</div>
        </div>
        <div className="cmp-arrow">→</div>
        <div className="cmp-file-card cmp-file-card--right">
          <div className="cmp-file-tag cmp-file-tag--right">Versión 2</div>
          <div className="cmp-file-name" title={file2.name}>{file2.name}</div>
          <div className="cmp-file-meta">{file2.size}</div>
          <div className="cmp-file-hash" title={file2.hash}>MD5 {file2.hash.slice(0, 12)}…</div>
        </div>
      </div>

      {/* Alertas críticas */}
      {critical.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--crit">Alertas críticas</h2>
          <div className="cmp-change-list">
            {critical.map((c, i) => (
              <ChangeItem key={i} c={c} colorCls="cmp-change-item--crit" />
            ))}
          </div>
        </section>
      )}

      {/* Advertencias */}
      {warnings.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--warn">Advertencias</h2>
          <div className="cmp-change-list">
            {warnings.map((c, i) => (
              <ChangeItem key={i} c={c} colorCls="cmp-change-item--warn" />
            ))}
          </div>
        </section>
      )}

      {/* Sin cambios */}
      {ok.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--ok">Sin cambios</h2>
          <div className="cmp-change-list">
            {ok.map((c, i) => (
              <ChangeItem key={i} c={c} colorCls="cmp-change-item--ok" />
            ))}
          </div>
        </section>
      )}

      {/* Consistencia de software entre versiones */}
      {comparison.software_consistency && (
        <section className="cmp-section">
          <h2 className="cmp-section-title">Huella de software</h2>
          {comparison.software_consistency.match ? (
            <div className="cmp-soft-card cmp-soft-card--ok">
              <div className="cmp-soft-label" style={{ color: 'var(--success)' }}>
                {comparison.software_consistency.label}
              </div>
              <div className="cmp-soft-tags">
                {comparison.software_consistency.soft1.map(s => (
                  <span key={s} className="cmp-soft-tag">{s}</span>
                ))}
              </div>
              <p className="cmp-soft-human">{comparison.software_consistency.human}</p>
            </div>
          ) : (
            <div className="cmp-soft-card cmp-soft-card--warn">
              <div className="cmp-soft-label" style={{ color: 'var(--warning)' }}>
                {comparison.software_consistency.label}
              </div>
              <div style={{ display: 'flex', gap: '24px', flexWrap: 'wrap' }}>
                <div>
                  <div className="cmp-val-tag" style={{ marginBottom: '6px', display: 'inline-block' }}>V1</div>
                  <div className="cmp-soft-tags">
                    {comparison.software_consistency.soft1.map(s => (
                      <span key={s} className="cmp-soft-tag">{s}</span>
                    ))}
                  </div>
                </div>
                <div>
                  <div className="cmp-val-tag cmp-val-tag--right" style={{ marginBottom: '6px', display: 'inline-block' }}>V2</div>
                  <div className="cmp-soft-tags">
                    {comparison.software_consistency.soft2.map(s => (
                      <span key={s} className="cmp-soft-tag">{s}</span>
                    ))}
                  </div>
                </div>
              </div>
              <p className="cmp-soft-human">{comparison.software_consistency.human}</p>
            </div>
          )}
        </section>
      )}

      {/* Tabla de metadata */}
      {metadata_diff.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title">Diferencias en propiedades</h2>
          <div className="cmp-meta-table">
            <div className="cmp-meta-head">
              <span>Campo</span>
              <span>Versión 1</span>
              <span>Versión 2</span>
            </div>
            {metadata_diff.map((d, i) => (
              <div key={i} className="cmp-meta-row">
                <span className="cmp-meta-key">{d.key}</span>
                <span className="cmp-meta-val">{d.v1}</span>
                <span className="cmp-meta-val cmp-meta-val--changed">{d.v2}</span>
              </div>
            ))}
          </div>
        </section>
      )}

    </div>
  );
}
