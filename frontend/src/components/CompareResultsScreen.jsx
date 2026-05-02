import { IcoBack, IcoCheck, IcoWarn, IcoError } from './Icons';

function VerdictBanner({ verdict, label }) {
  const map = {
    none:        { cls: 'cmp-verdict--ok',   icon: <IcoCheck s={20} />,  title: label },
    minor:       { cls: 'cmp-verdict--warn', icon: <IcoWarn  s={20} />,  title: label },
    significant: { cls: 'cmp-verdict--crit', icon: <IcoError s={20} />,  title: label },
  };
  const { cls, icon, title } = map[verdict] ?? map.minor;
  return (
    <div className={`cmp-verdict ${cls}`}>
      {icon}
      <span>{title}</span>
    </div>
  );
}

function ChangeIcon({ type }) {
  if (type === 'critical') return <IcoError s={14} />;
  if (type === 'warning')  return <IcoWarn  s={14} />;
  return <IcoCheck s={14} />;
}

function SimilarityBar({ ratio }) {
  const pct = Math.round(ratio * 100);
  const color = pct >= 95 ? 'var(--success)' : pct >= 80 ? 'var(--warning)' : 'var(--danger)';
  return (
    <div className="cmp-sim-wrap">
      <div className="cmp-sim-label">
        <span>Similitud de contenido</span>
        <span style={{ color, fontWeight: 700, fontFamily: 'var(--mono)' }}>{pct}%</span>
      </div>
      <div className="prog-track" style={{ marginTop: '6px' }}>
        <div className="prog-fill" style={{ width: `${pct}%`, background: color, transition: 'width 0.8s ease' }} />
      </div>
    </div>
  );
}

export default function CompareResultsScreen({ comparison, onReset }) {
  const { verdict, verdict_label, changes, metadata_diff, text_similarity, file1, file2 } = comparison;

  const critical = changes.filter(c => c.type === 'critical');
  const warnings = changes.filter(c => c.type === 'warning');
  const ok       = changes.filter(c => c.type === 'ok');

  return (
    <div className="cmp-results-wrap fade-up">
      {/* Cabecera */}
      <div className="cmp-res-hdr">
        <button className="btn btn-ghost" onClick={onReset} style={{ alignSelf: 'flex-start' }}>
          <IcoBack /> Nueva comparación
        </button>
        <VerdictBanner verdict={verdict} label={verdict_label} />
      </div>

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

      {/* Barra de similitud de texto */}
      <SimilarityBar ratio={text_similarity} />

      {/* Cambios detectados */}
      {critical.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--crit">Alertas críticas</h2>
          <div className="cmp-change-list">
            {critical.map((c, i) => (
              <div key={i} className="cmp-change-item cmp-change-item--crit">
                <div className="cmp-change-head">
                  <ChangeIcon type="critical" />
                  <strong className="cmp-change-field">{c.field}</strong>
                </div>
                <div className="cmp-change-values">
                  <div className="cmp-val"><span className="cmp-val-tag">V1</span><span>{c.v1}</span></div>
                  <div className="cmp-val-arrow">→</div>
                  <div className="cmp-val"><span className="cmp-val-tag cmp-val-tag--right">V2</span><span>{c.v2}</span></div>
                </div>
                <p className="cmp-change-desc">{c.desc}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {warnings.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--warn">Advertencias</h2>
          <div className="cmp-change-list">
            {warnings.map((c, i) => (
              <div key={i} className="cmp-change-item cmp-change-item--warn">
                <div className="cmp-change-head">
                  <ChangeIcon type="warning" />
                  <strong className="cmp-change-field">{c.field}</strong>
                </div>
                <div className="cmp-change-values">
                  <div className="cmp-val"><span className="cmp-val-tag">V1</span><span>{c.v1}</span></div>
                  <div className="cmp-val-arrow">→</div>
                  <div className="cmp-val"><span className="cmp-val-tag cmp-val-tag--right">V2</span><span>{c.v2}</span></div>
                </div>
                <p className="cmp-change-desc">{c.desc}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {ok.length > 0 && (
        <section className="cmp-section">
          <h2 className="cmp-section-title cmp-section-title--ok">Sin cambios</h2>
          <div className="cmp-change-list">
            {ok.map((c, i) => (
              <div key={i} className="cmp-change-item cmp-change-item--ok">
                <div className="cmp-change-head">
                  <ChangeIcon type="ok" />
                  <strong className="cmp-change-field">{c.field}</strong>
                </div>
                <p className="cmp-change-desc">{c.desc}</p>
              </div>
            ))}
          </div>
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
