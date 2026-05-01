import { useState } from 'react';
import ScoreGauge from './ScoreGauge';
import { IcoBack, IcoDownload, IcoCheck, IcoWarn, IcoError, IcoChevron } from './Icons';

export default function ResultsScreen({ file, result, onReset }) {
  const [open, setOpen] = useState(false);
  const r = result;

  const verdict = r.score >= 75
    ? { label: 'Confiable',            cls: 'v-ok'   }
    : r.score >= 50
    ? { label: 'Revisión recomendada', cls: 'v-warn' }
    : { label: 'No confiable',         cls: 'v-fail' };

  const ftypeCls = (r.filetype || '').toLowerCase();
  const pagesLabel = r.pages > 0 ? `${r.pages} página${r.pages !== 1 ? 's' : ''} · ` : '';

  const downloadReport = () => {
    const lines = [
      '='.repeat(60),
      'INFORME DOCVERIFY — VERIFICACIÓN FORENSE DE DOCUMENTOS',
      '='.repeat(60),
      `Archivo:     ${r.filename}`,
      `Tipo:        ${r.filetype}`,
      `Tamaño:      ${r.filesize}`,
      `Analizado:   ${r.scanned}`,
      `Score:       ${r.score}/100`,
      '',
    ];
    if (r.critical.length) {
      lines.push('ALERTAS CRÍTICAS', '-'.repeat(40));
      r.critical.forEach(i => { lines.push(`  ✗ ${i.label}`, `    ${i.desc}`); });
      lines.push('');
    }
    if (r.warnings.length) {
      lines.push('ADVERTENCIAS', '-'.repeat(40));
      r.warnings.forEach(i => { lines.push(`  ⚠ ${i.label}`, `    ${i.desc}`); });
      lines.push('');
    }
    if (r.ok.length) {
      lines.push('VERIFICACIONES CORRECTAS', '-'.repeat(40));
      r.ok.forEach(i => { lines.push(`  ✓ ${i.label}`); });
      lines.push('');
    }
    if (r.meta.length) {
      lines.push('PROPIEDADES DEL DOCUMENTO', '-'.repeat(40));
      r.meta.forEach(m => { lines.push(`  ${m.k.padEnd(28)} ${m.v}`); });
    }
    const blob = new Blob([lines.join('\n')], { type: 'text/plain' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = `docverify-${r.filename.replace(/\.[^.]+$/, '')}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="results-wrap fade-up">
      <div className="res-hdr">
        <div className="res-finfo">
          <div className={`res-ficon ${ftypeCls}`}>{r.filetype}</div>
          <div>
            <div className="res-fname">{file.name || r.filename}</div>
            <div className="res-fsub">{pagesLabel}{r.filesize} · Analizado el {r.scanned}</div>
          </div>
        </div>
        <div className="res-btns">
          <button className="btn btn-ghost" onClick={onReset}><IcoBack /> Nuevo análisis</button>
          <button className="btn btn-primary" onClick={downloadReport}><IcoDownload /> Descargar informe</button>
        </div>
      </div>

      <div className="score-alerts">
        <div className="score-card">
          <div className="score-lbl">Índice de confianza</div>
          <ScoreGauge score={r.score} />
          <div className={`score-verdict ${verdict.cls}`}>{verdict.label}</div>
          <div className="score-note">
            {r.critical.length > 0
              ? `${r.critical.length} inconsistencia${r.critical.length !== 1 ? 's' : ''} crítica${r.critical.length !== 1 ? 's' : ''} detectada${r.critical.length !== 1 ? 's' : ''}. Se recomienda revisión profesional antes de usar este documento.`
              : r.warnings.length > 0
              ? `${r.warnings.length} advertencia${r.warnings.length !== 1 ? 's' : ''} detectada${r.warnings.length !== 1 ? 's' : ''}. Revisa los detalles antes de validar el documento.`
              : 'No se detectaron inconsistencias significativas en el documento.'
            }
          </div>
        </div>

        <div className="alerts-stack">
          {r.critical.length > 0 && (
            <div className="alert-group">
              <div className="ag-hdr">
                <div className="ag-title"><span className="dot dot-r" />Alertas críticas</div>
                <span className="ag-cnt cnt-r">{r.critical.length}</span>
              </div>
              <div className="alert-items">
                {r.critical.map((a, i) => (
                  <div key={i} className="aitem r">
                    <div className="aitem-ico"><IcoError /></div>
                    <div><div className="aitem-label">{a.label}</div><div className="aitem-desc">{a.desc}</div></div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {r.warnings.length > 0 && (
            <div className="alert-group">
              <div className="ag-hdr">
                <div className="ag-title"><span className="dot dot-y" />Advertencias</div>
                <span className="ag-cnt cnt-y">{r.warnings.length}</span>
              </div>
              <div className="alert-items">
                {r.warnings.map((a, i) => (
                  <div key={i} className="aitem y">
                    <div className="aitem-ico"><IcoWarn /></div>
                    <div><div className="aitem-label">{a.label}</div><div className="aitem-desc">{a.desc}</div></div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="alert-group">
            <div className="ag-hdr">
              <div className="ag-title"><span className="dot dot-g" />Verificaciones correctas</div>
              <span className="ag-cnt cnt-g">{r.ok.length}</span>
            </div>
            <div className={`alert-items${r.ok.length > 2 ? ' two-col' : ''}`}>
              {r.ok.map((a, i) => (
                <div key={i} className="aitem g">
                  <div className="aitem-ico"><IcoCheck /></div>
                  <div><div className="aitem-label">{a.label}</div><div className="aitem-desc">{a.desc}</div></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {r.meta.length > 0 && (
        <div className="section">
          <div className="sec-title">Propiedades del documento</div>
          <div className="meta-grid">
            {r.meta.map(m => (
              <div key={m.k} className="mitem">
                <div className="mkey">{m.k}</div>
                <div className="mval">{m.v}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {r.raw.length > 0 && (
        <>
          <button className={`coll-btn${open ? ' is-open' : ''}`} onClick={() => setOpen(o => !o)}>
            <span>Ver detalles técnicos completos</span>
            <IcoChevron open={open} />
          </button>
          {open && (
            <div className="coll-body">
              <table className="raw-tbl">
                <thead>
                  <tr><th>Campo</th><th>Valor</th><th>Fuente</th></tr>
                </thead>
                <tbody>
                  {r.raw.map(row => (
                    <tr key={row.f}>
                      <td className="tbl-f">{row.f}</td>
                      <td className="tbl-v">{row.v || '—'}</td>
                      <td className="tbl-s">{row.s}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}
