import { useContext } from 'react';
import { CFOChatContexto } from '../context/cfoChatContexto';

/** Historial y chat del CFO AI compartidos por encima de las páginas. */
export function useCFOChat() {
  const valor = useContext(CFOChatContexto);
  if (!valor) throw new Error('useCFOChat se usa dentro de CFOChatProvider');
  return valor;
}
export default useCFOChat;
