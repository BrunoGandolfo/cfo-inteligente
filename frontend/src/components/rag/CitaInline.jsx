import PropTypes from 'prop-types';

/**
 * Cita inline clickeable dentro del informe RAG.
 *
 * Render: span con estilo de enlace. Al click hace scroll hasta el
 * DocumentoCard correspondiente identificado por su id en el DOM
 * (`#doc-{id}`). Si no hay `documentoId`, queda como span no clickeable.
 */
function CitaInline({ texto, numero, anio, documentoId, tema }) {
  const clickable = Boolean(documentoId);

  const handleClick = (e) => {
    if (!clickable) return;
    e.preventDefault();
    const el = document.getElementById(`doc-${documentoId}`);
    if (!el) return;
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    // Realce temporal
    el.classList.add('ring-2', 'ring-accent');
    window.setTimeout(() => {
      el.classList.remove('ring-2', 'ring-accent');
    }, 1600);
  };

  const tooltip = [
    tema || null,
    numero && anio ? `Res. URCDP ${numero}/${anio}` : null,
  ]
    .filter(Boolean)
    .join(' — ');

  const label = texto || (numero && anio ? `Res. URCDP ${numero}/${anio}` : 'cita');

  if (!clickable) {
    return (
      <span className="text-text-secondary italic" title={tooltip || undefined}>
        [{label}]
      </span>
    );
  }

  return (
    <a
      href={`#doc-${documentoId}`}
      onClick={handleClick}
      title={tooltip || undefined}
      className="text-accent hover:text-accent-hover underline decoration-dotted underline-offset-2 cursor-pointer font-medium"
    >
      [{label}]
    </a>
  );
}

CitaInline.propTypes = {
  texto: PropTypes.string,
  numero: PropTypes.string,
  anio: PropTypes.string,
  documentoId: PropTypes.string,
  tema: PropTypes.string,
};

export default CitaInline;
