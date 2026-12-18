import { useRef } from 'react';
import PropTypes from 'prop-types';
import { useConversaciones } from '../hooks/useConversaciones';
import { useStreamingChat } from '../hooks/useStreamingChat';
import { crearTurnos } from '../utils/turnos';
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
  // Turnos de las acciones del usuario (abrir, nueva, preguntar, borrar): viven acá
  // y no en la página para que una carga iniciada antes de salir y volver quede
  // invalidada por lo que el usuario haga después en la página nueva.
  const turnos = useRef(null);
  if (!turnos.current) turnos.current = crearTurnos();
  return <CFOChatContexto.Provider value={{ historial, chat, turnos: turnos.current }}>{children}</CFOChatContexto.Provider>;
}
CFOChatProvider.propTypes = { children: PropTypes.node };
export default CFOChatProvider;
