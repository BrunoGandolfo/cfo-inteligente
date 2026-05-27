import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import { Eye, Sparkles } from 'lucide-react';

function formatearFecha(fechaStr) {
  if (!fechaStr) return '-';
  try {
    // fecha viene como YYYY-MM-DD; parsear evitando timezone shifts
    const [y, m, d] = fechaStr.split('-').map(Number);
    if (!y || !m || !d) return fechaStr;
    return format(new Date(y, m - 1, d), 'dd/MM/yyyy', { locale: es });
  } catch {
    return fechaStr;
  }
}

function SentenciaRow({ sentencia, onVer }) {
  const materias = Array.isArray(sentencia.materias) ? sentencia.materias : [];
  const materiasVisibles = materias.slice(0, 3);
  const materiasExtra = materias.length - materiasVisibles.length;

  return (
    <tr className="hover:bg-surface-alt/60">
      <td className="px-4 py-2.5 whitespace-nowrap text-text-primary font-medium">
        {sentencia.numero || '-'}
      </td>
      <td className="px-4 py-2.5 text-text-secondary max-w-[260px] truncate" title={sentencia.sede || ''}>
        {sentencia.sede || '-'}
      </td>
      <td className="px-4 py-2.5 whitespace-nowrap text-text-secondary text-xs">
        {formatearFecha(sentencia.fecha)}
      </td>
      <td className="px-4 py-2.5">
        <div className="flex flex-wrap gap-1">
          {materiasVisibles.length === 0 ? (
            <span className="text-xs text-text-muted">-</span>
          ) : (
            materiasVisibles.map((m, idx) => (
              <span
                key={`${m}-${idx}`}
                className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-accent-soft text-accent"
              >
                {m}
              </span>
            ))
          )}
          {materiasExtra > 0 ? (
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] text-text-muted bg-surface-alt">
              +{materiasExtra}
            </span>
          ) : null}
        </div>
      </td>
      <td className="px-4 py-2.5 whitespace-nowrap text-center">
        {sentencia.tiene_resumen_ia ? (
          <span
            className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-medium bg-success/10 text-success"
            title="Tiene resumen generado por IA"
          >
            <Sparkles className="w-3 h-3" />
            Resumen IA
          </span>
        ) : (
          <span className="text-xs text-text-muted">—</span>
        )}
      </td>
      <td className="px-4 py-2.5 whitespace-nowrap text-center">
        <button
          type="button"
          onClick={() => onVer(sentencia.id)}
          className="inline-flex items-center gap-1 px-2 py-1 text-xs text-accent hover:bg-accent-soft rounded-md"
          title="Ver detalle"
        >
          <Eye className="w-4 h-4" />
          Ver
        </button>
      </td>
    </tr>
  );
}

export default SentenciaRow;
