import { useState, useRef, useCallback, useEffect } from 'react';
import toast from 'react-hot-toast';
import { readSSEStream } from '../utils/sseHelper';

/**
 * Chat del CFO AI con streaming SSE (fetch nativo: axios no lee streams).
 *
 * Conserva la conversación entera en pantalla y, por cada respuesta, los
 * pasos que informa el servidor (eventos `status`), para mostrar en qué está
 * mientras trabaja. `onRespuestaTerminada` avisa cuando una respuesta quedó
 * guardada (para refrescar el historial).
 */
export function useStreamingChat({ onRespuestaTerminada } = {}) {
  const [messages, setMessages] = useState([]);
  const [isTyping, setIsTyping] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const abortControllerRef = useRef(null);

  const actualizar = (id, cambios) => setMessages((prev) => prev.map((m) => (m.id === id ? { ...m, ...cambios(m) } : m)));

  const sendMessage = useCallback(async (message) => {
    const pregunta = message.trim();
    if (!pregunta || isTyping) return;
    setIsTyping(true);

    const respuestaId = `r-${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      { id: `p-${Date.now()}`, role: 'user', content: pregunta, timestamp: new Date() },
      { id: respuestaId, role: 'assistant', content: '', timestamp: new Date(), streaming: true, pasos: [] },
    ]);

    let idConversacion = conversationId;
    try {
      const controller = new AbortController();
      abortControllerRef.current = controller;
      const response = await fetch(`${import.meta.env.VITE_API_URL}/api/cfo/ask-stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ pregunta, ...(conversationId && { conversation_id: conversationId }) }),
        signal: controller.signal,
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      let texto = '';
      await readSSEStream(response.body, async ({ event, data }) => {
        try {
          if (event === 'conversation_id') {
            idConversacion = JSON.parse(data).id;
            setConversationId(idConversacion);
          } else if (event === 'status') {
            const { message: paso } = JSON.parse(data);
            if (paso) actualizar(respuestaId, (m) => ({ pasos: [...(m.pasos || []), paso] }));
          } else if (event === 'token') {
            texto += data;
            actualizar(respuestaId, () => ({ content: texto }));
          } else if (event === 'done') {
            const parsed = JSON.parse(data);
            actualizar(respuestaId, () => ({ streaming: false, backendId: parsed.mensaje_id }));
            if (parsed.conversation_id) {
              idConversacion = parsed.conversation_id;
              setConversationId(idConversacion);
            }
          } else if (event === 'error') {
            const errorMsg = JSON.parse(data).message || 'Error desconocido';
            toast.error(errorMsg);
            actualizar(respuestaId, () => ({ content: `No pude responder: ${errorMsg}`, streaming: false, error: true }));
          }
        } catch (e) {
          console.error('Error leyendo evento SSE:', e, data);
        }
      });
      // Si el stream se cortó sin 'done', que no quede "pensando" para siempre.
      actualizar(respuestaId, () => ({ streaming: false }));
      onRespuestaTerminada?.(idConversacion);
    } catch (error) {
      if (error.name !== 'AbortError') {
        console.error('Error en streaming:', error);
        toast.error('Error al procesar la pregunta');
        actualizar(respuestaId, () => ({ content: 'Lo siento, hubo un error al procesar tu pregunta.', streaming: false, error: true }));
      } else {
        actualizar(respuestaId, () => ({ streaming: false }));
      }
    } finally {
      setIsTyping(false);
      abortControllerRef.current = null;
    }
  }, [conversationId, isTyping, onRespuestaTerminada]);

  // Si quien tiene el chat desaparece (al cerrar sesión se desmonta el layout),
  // cortar la respuesta en curso en vez de dejarla corriendo sin dueño.
  useEffect(() => () => abortControllerRef.current?.abort(), []);

  const cancelStream = useCallback(() => {
    abortControllerRef.current?.abort();
  }, []);

  /** Muestra una conversación guardada (mensajes ya convertidos) y sigue en ella. */
  const cargarConversacion = useCallback((id, mensajes) => {
    abortControllerRef.current?.abort();
    setConversationId(id);
    setMessages(mensajes);
  }, []);

  const nuevaConversacion = useCallback(() => {
    abortControllerRef.current?.abort();
    setConversationId(null);
    setMessages([]);
  }, []);

  return { messages, isTyping, conversationId, sendMessage, cancelStream, cargarConversacion, nuevaConversacion };
}

export default useStreamingChat;
