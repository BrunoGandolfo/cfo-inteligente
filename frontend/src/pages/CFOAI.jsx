import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowUp, History, Square } from 'lucide-react';
import HistorialConversaciones from '../components/cfo/HistorialConversaciones';
import MensajeCFO from '../components/cfo/MensajeCFO';
import { useCFOChat } from '../hooks/useCFOChat';
import { estadoLimite } from '../utils/conversaciones';
import { crearTurnos } from '../utils/turnos';

const SUGERENCIAS = [
  ['¿Cuál es la rentabilidad de este mes?', 'Ingresos, gastos y margen'],
  ['¿Cuánto facturamos este año por área?', 'Con comparación contra el año pasado'],
  ['¿Quiénes son los clientes que más facturan?', 'Los primeros del año'],
  ['¿Cuánto retiró cada socio este año?', 'Retiros y distribuciones'],
];

function CFOAI() {
  const esSocio = localStorage.getItem('esSocio')?.toLowerCase() === 'true';
  // Estado compartido (context/CFOChatContext): sobrevive a salir y volver a la página.
  const { historial, chat } = useCFOChat();
  const { conversaciones, loading, recargar, abrir, eliminar } = historial;
  const { messages, isTyping, conversationId, sendMessage, cancelStream, cargarConversacion, nuevaConversacion } = chat;
  const [texto, setTexto] = useState('');
  const [verHistorial, setVerHistorial] = useState(false);
  const scrollRef = useRef(null);
  const textareaRef = useRef(null);
  // Abrir una conversación es asíncrono: si mientras carga el usuario abre otra,
  // empieza una nueva o pregunta, la carga vieja ya no debe aplicarse.
  const turnos = useRef(crearTurnos()).current;

  // Al abrir la página, traer el historial al día.
  useEffect(() => { if (esSocio) recargar(); }, [esSocio, recargar]);

  const limite = estadoLimite(messages);
  const actual = conversaciones.find((c) => c.id === conversationId);
  const titulo = conversationId ? (actual?.titulo || 'Conversación') : 'Nueva conversación';

  // Seguir la respuesta mientras llega.
  const ultimo = messages[messages.length - 1];
  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
  }, [messages.length, ultimo?.content, ultimo?.pasos?.length]);

  // La caja de texto crece con el contenido, hasta un tope.
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [texto]);

  const enviar = useCallback((pregunta) => {
    if (!pregunta.trim() || isTyping || limite === 'limite') return;
    turnos.tomar();
    setTexto('');
    sendMessage(pregunta);
  }, [isTyping, limite, sendMessage, turnos]);

  const alAbrir = async (id) => {
    setVerHistorial(false);
    const turno = turnos.tomar();
    if (id === conversationId) return;
    const mensajes = await abrir(id);
    if (mensajes && turnos.vigente(turno)) cargarConversacion(id, mensajes);
  };
  const alNueva = () => { turnos.tomar(); setVerHistorial(false); nuevaConversacion(); textareaRef.current?.focus(); };
  const alEliminar = async (id) => {
    if (!window.confirm('¿Borrar esta conversación? Deja de aparecer en tu historial.')) return;
    const turno = turnos.actual();
    // Solo limpiar si era la abierta y el usuario no hizo nada más mientras se borraba.
    if (await eliminar(id) && id === conversationId && turnos.vigente(turno)) nuevaConversacion();
  };

  if (!esSocio) {
    return <p className="text-text-secondary">El CFO AI está disponible solo para socios.</p>;
  }

  return (
    <div className="flex flex-col gap-4 h-[calc(100dvh-7rem)] lg:h-[calc(100dvh-7.5rem)] min-h-[520px]">
      <div className="flex flex-wrap items-end gap-3">
        <div className="flex-1 min-w-[220px]">
          <h1 className="text-2xl font-semibold tracking-tight text-text-primary truncate">{titulo}</h1>
          <p className="mt-1 text-sm text-text-secondary">
            {conversationId ? 'Guardada · podés retomarla cuando quieras' : 'Preguntá en tus palabras, como se lo preguntarías al contador'}
          </p>
        </div>
        <button type="button" onClick={() => setVerHistorial((v) => !v)} aria-expanded={verHistorial}
          className="lg:hidden inline-flex items-center gap-2 min-h-[40px] px-3 rounded-lg border border-border-strong bg-surface text-sm font-medium text-text-primary">
          <History className="w-4 h-4" />Conversaciones
        </button>
      </div>

      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-[260px_minmax(0,1fr)] gap-5">
        <aside className={`${verHistorial ? 'flex' : 'hidden'} lg:flex flex-col min-h-0 bg-surface border border-border rounded-xl shadow-card p-3 max-h-[60vh] lg:max-h-none`}>
          <HistorialConversaciones conversaciones={conversaciones} loading={loading} actualId={conversationId}
            onAbrir={alAbrir} onNueva={alNueva} onEliminar={alEliminar} deshabilitado={isTyping} />
        </aside>

        <section aria-label="Conversación" className={`${verHistorial ? 'hidden lg:flex' : 'flex'} flex-col min-h-0 bg-surface border border-border rounded-xl shadow-card overflow-hidden`}>
          <div ref={scrollRef} className="flex-1 min-h-0 overflow-y-auto">
            <div className="max-w-[820px] mx-auto px-4 sm:px-6 py-6 flex flex-col gap-6">
              {messages.length === 0 ? (
                <div className="flex flex-col gap-6 pt-6">
                  <div className="text-center flex flex-col items-center gap-2">
                    <h2 className="text-xl font-semibold text-text-primary">¿Qué querés saber de las finanzas del estudio?</h2>
                    <p className="max-w-[520px] text-sm text-text-secondary leading-relaxed">
                      Las cifras salen de la base de datos del sistema. La IA no hace cuentas: arma la consulta, la base calcula y la IA te lo explica.
                    </p>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {SUGERENCIAS.map(([pregunta, pista]) => (
                      <button key={pregunta} type="button" onClick={() => enviar(pregunta)}
                        className="text-left border border-border-strong rounded-lg bg-surface px-4 py-3 hover:bg-surface-alt hover:border-accent/50 transition-colors">
                        <span className="block font-medium text-sm text-text-primary">{pregunta}</span>
                        <span className="block text-xs text-text-muted mt-1">{pista}</span>
                      </button>
                    ))}
                  </div>
                </div>
              ) : messages.map((m) => <MensajeCFO key={m.id} mensaje={m} />)}
            </div>
          </div>

          <div className="border-t border-border bg-surface px-4 sm:px-6 py-3">
            <div className="max-w-[820px] mx-auto flex flex-col gap-2">
              {limite !== 'ok' ? (
                <div role="status" className={`flex flex-wrap items-center gap-2 text-[13px] rounded-lg px-3 py-2 ${limite === 'limite' ? 'bg-danger/10 text-danger' : 'bg-warning/10 text-warning'}`}>
                  <span className="flex-1 min-w-[200px]">
                    {limite === 'limite'
                      ? 'Esta conversación llegó a su largo máximo. Empezá una nueva para seguir.'
                      : 'Esta conversación ya es larga: las respuestas pueden perder precisión. Conviene empezar una nueva.'}
                  </span>
                  <button type="button" onClick={alNueva} className="font-semibold underline underline-offset-2">Nueva conversación</button>
                </div>
              ) : null}
              <form className="flex gap-2 items-end" onSubmit={(e) => { e.preventDefault(); enviar(texto); }}>
                <label htmlFor="pregunta-cfo" className="sr-only">Pregunta para el CFO AI</label>
                <textarea id="pregunta-cfo" ref={textareaRef} rows={1} value={texto} disabled={limite === 'limite'}
                  onChange={(e) => setTexto(e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); enviar(texto); } }}
                  placeholder="Preguntá lo que quieras sobre las finanzas…"
                  className="flex-1 resize-none rounded-lg border border-border-strong bg-surface px-3.5 py-2.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-accent/40 disabled:opacity-60" />
                {isTyping ? (
                  <button type="button" onClick={cancelStream} aria-label="Detener respuesta"
                    className="shrink-0 w-11 h-11 rounded-lg border border-border-strong bg-surface text-text-primary inline-flex items-center justify-center hover:bg-surface-alt">
                    <Square className="w-4 h-4" fill="currentColor" />
                  </button>
                ) : (
                  <button type="submit" aria-label="Enviar pregunta" disabled={!texto.trim() || limite === 'limite'}
                    className="shrink-0 w-11 h-11 rounded-lg bg-accent text-white inline-flex items-center justify-center hover:bg-accent-hover disabled:opacity-50">
                    <ArrowUp className="w-5 h-5" strokeWidth={2.5} />
                  </button>
                )}
              </form>
              <span className="hidden sm:block text-xs text-text-muted">Enter envía · Shift+Enter, nueva línea</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

export default CFOAI;
