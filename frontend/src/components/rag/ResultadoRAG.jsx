import { useEffect, useMemo, useState } from 'react';
import PropTypes from 'prop-types';
import ReactMarkdown from 'react-markdown';
import { AlertTriangle, BookMarked, Loader2 } from 'lucide-react';
import DocumentoCard from './DocumentoCard';
import CitaInline from './CitaInline';

// Captura bloques [Res. URCDP ...] (uno o varios separados por ; dentro).
const RE_BLOQUE_CITA = /\[Res\.\s*URCDP\s+[^\]]+\]/g;
// Dentro del bloque, una cita individual: "Res. URCDP <num>/<anio>".
// numero puede ser compuesto: "12/018", "12/2018", "12/018/2018". El año es
// el último segmento numérico de 2-4 dígitos.
const RE_CITA_ITEM = /Res\.\s*URCDP\s+([^;]+?)\s*\/\s*(\d{2,4})(?=\s*(?:;|$))/g;

/**
 * Empareja una cita (numero, anio) con un documento de la lista por:
 *  1) match exacto de numero Y anio (string).
 *  2) match parcial: numero del doc termina con el numero citado.
 *  3) sólo por anio (fallback débil).
 */
function emparejarDocumento(documentos, numero, anio) {
  if (!Array.isArray(documentos) || documentos.length === 0) return null;
  const numStr = String(numero || '').trim();
  const anioStr = String(anio || '').trim();

  let m = documentos.find(d => String(d.numero || '').trim() === numStr && String(d.anio || '').trim() === anioStr);
  if (m) return m;

  m = documentos.find(d => {
    const dn = String(d.numero || '').trim();
    return dn && (dn === numStr || dn.endsWith(`/${numStr}`) || dn.startsWith(`${numStr}/`));
  });
  if (m) return m;

  if (anioStr) {
    m = documentos.find(d => String(d.anio || '').trim() === anioStr);
    if (m) return m;
  }
  return null;
}

/**
 * Divide un string en segmentos: texto plano + citas reemplazadas por
 * <CitaInline />. Devuelve array de React nodes.
 */
function renderConCitas(texto, documentos) {
  if (!texto) return null;
  const partes = [];
  let cursor = 0;
  let bloqueMatch;
  let key = 0;
  RE_BLOQUE_CITA.lastIndex = 0;

  while ((bloqueMatch = RE_BLOQUE_CITA.exec(texto)) !== null) {
    if (bloqueMatch.index > cursor) {
      partes.push(texto.slice(cursor, bloqueMatch.index));
    }
    const contenidoBloque = bloqueMatch[0].slice(1, -1); // sin corchetes
    const items = contenidoBloque.split(';').map(s => s.trim()).filter(Boolean);

    items.forEach((item, idx) => {
      // re-extract numero/anio del item
      RE_CITA_ITEM.lastIndex = 0;
      const fullItemBuscando = `${item};`; // forzar separador para la regex
      const m = RE_CITA_ITEM.exec(fullItemBuscando);
      const numero = m ? m[1].trim() : null;
      const anio = m ? m[2].trim() : null;
      const doc = emparejarDocumento(documentos, numero, anio);

      if (idx === 0) partes.push('[');
      partes.push(
        <CitaInline
          key={`cita-${key}-${idx}`}
          texto={item}
          numero={numero}
          anio={anio}
          documentoId={doc?.id || null}
          tema={doc?.tema || null}
        />
      );
      if (idx < items.length - 1) partes.push('; ');
      if (idx === items.length - 1) partes.push(']');
    });

    cursor = bloqueMatch.index + bloqueMatch[0].length;
    key += 1;
  }

  if (cursor < texto.length) partes.push(texto.slice(cursor));
  return partes;
}

/** Markdown renderer que intercepta nodos de texto para inyectar CitaInline. */
function buildMarkdownComponents(documentos) {
  const transformChildren = (children) => {
    if (typeof children === 'string') {
      return renderConCitas(children, documentos);
    }
    if (Array.isArray(children)) {
      return children.map((child, i) => {
        if (typeof child === 'string') {
          return <span key={`s-${i}`}>{renderConCitas(child, documentos)}</span>;
        }
        return child;
      });
    }
    return children;
  };

  return {
    p: ({ children }) => (
      <p className="text-text-primary leading-relaxed mb-3">{transformChildren(children)}</p>
    ),
    li: ({ children }) => (
      <li className="text-text-primary leading-relaxed">{transformChildren(children)}</li>
    ),
    h1: ({ children }) => <h1 className="text-xl font-bold text-text-primary mt-4 mb-2">{children}</h1>,
    h2: ({ children }) => <h2 className="text-lg font-bold text-text-primary mt-4 mb-2">{children}</h2>,
    h3: ({ children }) => <h3 className="text-base font-semibold text-text-primary mt-3 mb-1.5">{children}</h3>,
    ul: ({ children }) => <ul className="list-disc pl-5 space-y-1 mb-3">{children}</ul>,
    ol: ({ children }) => <ol className="list-decimal pl-5 space-y-1 mb-3">{children}</ol>,
    strong: ({ children }) => <strong className="font-semibold text-text-primary">{children}</strong>,
    em: ({ children }) => <em className="italic">{children}</em>,
    blockquote: ({ children }) => (
      <blockquote className="border-l-2 border-accent/40 pl-3 italic text-text-secondary my-3">
        {children}
      </blockquote>
    ),
    code: ({ inline, children }) => inline ? (
      <code className="px-1 py-0.5 rounded bg-surface-alt text-xs font-mono">{children}</code>
    ) : (
      <pre className="bg-surface-alt rounded-md p-3 overflow-x-auto text-xs font-mono mb-3">
        <code>{children}</code>
      </pre>
    ),
  };
}

function LoadingState() {
  const [segundos, setSegundos] = useState(0);
  useEffect(() => {
    const t = window.setInterval(() => setSegundos(s => s + 1), 1000);
    return () => window.clearInterval(t);
  }, []);

  return (
    <div className="bg-surface border border-border/70 rounded-xl p-8">
      <div className="flex flex-col items-center text-center">
        <Loader2 className="w-8 h-8 text-accent animate-spin mb-3" />
        <h3 className="text-base font-semibold text-text-primary">
          Generando informe jurídico...
        </h3>
        <p className="text-sm text-text-secondary mt-1">
          Buscando en el corpus y redactando la respuesta. Suele tardar ~50s.
        </p>
        <p className="text-xs text-text-muted mt-3 tabular-nums">
          Tiempo transcurrido: {segundos}s
        </p>
      </div>

      <div className="mt-6 space-y-2 animate-pulse">
        <div className="h-3 bg-surface-alt rounded w-11/12" />
        <div className="h-3 bg-surface-alt rounded w-10/12" />
        <div className="h-3 bg-surface-alt rounded w-9/12" />
        <div className="h-3 bg-surface-alt rounded w-11/12" />
      </div>
    </div>
  );
}

function ErrorState({ mensaje }) {
  return (
    <div className="bg-danger/10 border border-danger/30 rounded-xl p-5 flex items-start gap-3">
      <AlertTriangle className="w-5 h-5 text-danger shrink-0 mt-0.5" />
      <div className="min-w-0">
        <h3 className="text-sm font-semibold text-danger">No se pudo generar el informe</h3>
        <p className="text-sm text-text-secondary mt-1 break-words">{mensaje}</p>
      </div>
    </div>
  );
}
ErrorState.propTypes = { mensaje: PropTypes.string.isRequired };

function ResultadoRAG({ respuesta, documentos, tiempos, loading, error, modeloUsado }) {
  const docs = useMemo(() => Array.isArray(documentos) ? documentos : [], [documentos]);
  const components = useMemo(() => buildMarkdownComponents(docs), [docs]);

  if (loading) return <LoadingState />;
  if (error) return <ErrorState mensaje={error} />;
  if (!respuesta) return null;

  return (
    <div className="space-y-6">
      {/* Informe */}
      <article className="bg-surface border border-border/70 rounded-xl p-5 sm:p-6">
        <div className="prose-rag max-w-none">
          <ReactMarkdown components={components}>{respuesta}</ReactMarkdown>
        </div>
      </article>

      {/* Fuentes */}
      {docs.length > 0 ? (() => {
        // Base de la normalización min-max: los scores RRF reales rondan 0.016
        // y están muy comprimidos. Sin esto todos mostrarían ~16%.
        const maxScore = Math.max(...docs.map(d => Number(d.score_rrf) || 0));
        return (
          <section>
            <div className="flex items-center gap-2 mb-3">
              <BookMarked className="w-4 h-4 text-accent" />
              <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wide">
                Fuentes consultadas
              </h2>
              <span className="text-xs text-text-muted">({docs.length})</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {docs.map(doc => (
                <DocumentoCard key={doc.id} documento={doc} maxScore={maxScore} />
              ))}
            </div>
          </section>
        );
      })() : null}

      {/* Footer: tiempos + modelo */}
      {tiempos || modeloUsado ? (
        <footer className="text-[11px] text-text-muted flex flex-wrap items-center gap-x-3 gap-y-1 pt-2 border-t border-border/60">
          {tiempos?.busqueda_ms !== undefined ? (
            <span>Búsqueda: <span className="tabular-nums">{tiempos.busqueda_ms}ms</span></span>
          ) : null}
          {tiempos?.generacion_ms !== undefined ? (
            <span>Generación: <span className="tabular-nums">{tiempos.generacion_ms}ms</span></span>
          ) : null}
          {modeloUsado ? (
            <span>Modelo: <span className="font-mono">{modeloUsado}</span></span>
          ) : null}
        </footer>
      ) : null}
    </div>
  );
}

ResultadoRAG.propTypes = {
  respuesta: PropTypes.string,
  documentos: PropTypes.array,
  tiempos: PropTypes.shape({
    busqueda_ms: PropTypes.number,
    generacion_ms: PropTypes.number,
  }),
  loading: PropTypes.bool,
  error: PropTypes.string,
  modeloUsado: PropTypes.string,
};

export default ResultadoRAG;
