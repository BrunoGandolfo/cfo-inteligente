import PropTypes from 'prop-types';
import { useConversaciones } from '../hooks/useConversaciones';
import { useStreamingChat } from '../hooks/useStreamingChat';
import { CFOChatContexto } from './cfoChatContexto';

/**
 * Estado del CFO AI por encima de las páginas: la conversación abierta y una
 * respuesta en curso sobreviven a ir a otra pantalla y volver (antes, al
 * salir, la respuesta seguía llegando a una página que ya no existía y al
 * volver no aparecía). Vive en el Layout; al cerrar sesión se desmonta y la
 * respuesta en curso se corta.
 */
export function CFOChatProvider({ children }) {
  // El historial se pide recién cuando se abre la página del CFO AI.
  const historial = useConversaciones({ cargarAlIniciar: false });
  const chat = useStreamingChat({ onRespuestaTerminada: historial.recargar });
  return <CFOChatContexto.Provider value={{ historial, chat }}>{children}</CFOChatContexto.Provider>;
}
CFOChatProvider.propTypes = { children: PropTypes.node };
export default CFOChatProvider;
