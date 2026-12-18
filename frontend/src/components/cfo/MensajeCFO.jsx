import { useState } from 'react';
import PropTypes from 'prop-types';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Check, Copy, FileDown, Loader2, Sparkles } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { exportarPdfCfo } from '../../services/exportarPdfCfo';

// Tablas del markdown con el mismo estilo que el resto del sistema, con scroll
// propio en pantallas chicas para no romper el ancho de la página.
const MARKDOWN = {
  table: (props) => (
    <div className="not-prose my-3 border border-border rounded-lg overflow-x-auto">
      <table className="w-full text-[13px] tabular-nums border-separate border-spacing-0" {...props} />
    </div>
  ),
  th: (props) => <th className="text-left font-medium text-xs text-text-muted bg-surface-alt px-3 py-2" {...props} />,
  td: (props) => <td className="border-t border-border px-3 py-2 text-text-primary" {...props} />,
};

function Pasos({ pasos }) {
  const lista = pasos.length ? pasos : ['Recibí tu pregunta'];
  return (
    <div role="status" aria-live="polite" className="border border-border rounded-lg bg-surface px-4 py-3 flex flex-col gap-2 max-w-md">
      <div className="flex items-center gap-2 font-medium text-sm text-text-primary">
        <Loader2 className="w-4 h-4 animate-spin text-accent motion-reduce:animate-none" aria-hidden="true" />Trabajando en tu pregunta
      </div>
      {lista.map((p, i) => {
        const ultimo = i === lista.length - 1;
        return (
          <div key={`${i}-${p}`} className={`flex gap-2 text-[13px] ${ultimo ? 'text-text-primary' : 'text-text-secondary'}`}>
            <span aria-hidden="true" className="w-4 text-center">{ultimo ? '·' : '✓'}</span>{p}
          </div>
        );
      })}
    </div>
  );
}
Pasos.propTypes = { pasos: PropTypes.arrayOf(PropTypes.string) };

/** Una pregunta (burbuja a la derecha) o una respuesta del CFO AI (ancho completo). */
export function MensajeCFO({ mensaje }) {
  const [copiado, setCopiado] = useState(false);
  const [exportando, setExportando] = useState(false);

  if (mensaje.role === 'user') {
    return (
      <div className="flex justify-end">
        <div className="max-w-[80%] bg-accent-soft text-text-primary rounded-2xl rounded-br-md px-4 py-2.5 leading-relaxed whitespace-pre-wrap">{mensaje.content}</div>
      </div>
    );
  }

  const esperando = mensaje.streaming && !mensaje.content;
  const terminado = !mensaje.streaming && mensaje.content && !mensaje.error;
  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(mensaje.content);
      setCopiado(true);
      setTimeout(() => setCopiado(false), 1500);
    } catch {
      toast.error('No se pudo copiar');
    }
  };
  const pdf = async () => {
    setExportando(true);
    await exportarPdfCfo(mensaje.backendId);
    setExportando(false);
  };

  return (
    <article className="flex flex-col gap-2.5">
      <div className="flex items-center gap-2 text-[13px] text-text-secondary">
        <span className="w-[22px] h-[22px] rounded-md bg-accent-soft text-accent inline-flex items-center justify-center"><Sparkles className="w-3.5 h-3.5" aria-hidden="true" /></span>
        <span className="font-semibold text-text-primary">CFO AI</span>
        {mensaje.timestamp ? <span className="tabular-nums">{format(mensaje.timestamp, 'HH:mm')}</span> : null}
      </div>
      {esperando ? <Pasos pasos={mensaje.pasos || []} /> : (
        <div className={`prose prose-sm max-w-none dark:prose-invert prose-p:my-1.5 prose-headings:my-2 prose-li:my-0.5 leading-relaxed ${mensaje.error ? 'text-danger' : ''}`}>
          <ReactMarkdown remarkPlugins={[remarkGfm]} components={MARKDOWN}>{mensaje.content}</ReactMarkdown>
          {mensaje.streaming ? <span className="inline-block w-1.5 h-4 align-text-bottom bg-accent animate-pulse motion-reduce:animate-none" aria-hidden="true" /> : null}
        </div>
      )}
      {terminado ? (
        <div className="flex flex-wrap gap-1.5">
          <button type="button" onClick={copiar}
            className="inline-flex items-center gap-1.5 text-xs text-text-secondary border border-border-strong rounded-md px-2.5 py-1 hover:bg-surface-alt">
            {copiado ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}{copiado ? 'Copiado' : 'Copiar'}
          </button>
          {mensaje.backendId ? (
            <button type="button" onClick={pdf} disabled={exportando}
              className="inline-flex items-center gap-1.5 text-xs text-text-secondary border border-border-strong rounded-md px-2.5 py-1 hover:bg-surface-alt disabled:opacity-60">
              {exportando ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileDown className="w-3.5 h-3.5" />}Exportar PDF
            </button>
          ) : null}
        </div>
      ) : null}
    </article>
  );
}

MensajeCFO.propTypes = { mensaje: PropTypes.object.isRequired };
export default MensajeCFO;
