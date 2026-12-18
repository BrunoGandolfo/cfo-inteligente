import { useEffect, useState } from 'react';
import PropTypes from 'prop-types';
import { X, Send, Sparkles, TrendingUp, DollarSign, BarChart3, CalendarDays, FileDown, Loader2 } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';
import clsx from 'clsx';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { useStreamingChat } from '../../hooks/useStreamingChat';
import axiosClient from '../../services/api/axiosClient';

export function ChatPanel({ isOpen, onClose }) {
  const [exportando, setExportando] = useState(null);
  
  const {
    messages,
    input,
    setInput,
    isTyping,
    conversationId,
    messagesEndRef,
    messagesContainerRef,
    textareaRef,
    sendMessage,
    clearHistory,
    scrollToBottom
  } = useStreamingChat();

  // Contador de mensajes del usuario para límite
  const mensajesUsuario = messages.filter(m => m.role === 'user').length;

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // Función para exportar mensaje a PDF
  const exportarPDF = async (mensajeId) => {
    if (!mensajeId || exportando) return;
    
    try {
      setExportando(mensajeId);
      
      const response = await axiosClient.post('/api/cfo/export-pdf',
        { mensaje_id: mensajeId },
        { responseType: 'blob' }
      );

      // Descargar el PDF
      const blob = response.data;
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const disposition = response.headers?.['content-disposition'];
      a.download = disposition?.split('filename=')[1]?.replace(/"/g, '') || 'reporte_cfo.pdf';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
    } catch (error) {
      console.error('Error exportando PDF:', error);
      alert(error.message);
    } finally {
      setExportando(null);
    }
  };

  // Auto-expand textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [input]);

  const sugerencias = [
    { icon: TrendingUp, text: '¿Cuál es la rentabilidad este mes?' },
    { icon: DollarSign, text: '¿Cuánto hemos facturado este año?' },
    { icon: BarChart3, text: 'Muéstrame el área más rentable' },
    { icon: CalendarDays, text: 'Comparar este trimestre vs anterior' },
  ];

  const handleSend = () => {
    if (!input.trim() || isTyping) return;
    sendMessage(input);
  };

  const handleSuggestionClick = (text) => {
    setInput(text);
    textareaRef.current?.focus();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearHistory = () => {
    clearHistory();
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Overlay para móvil */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/20 z-40 lg:hidden"
          />

          {/* Panel */}
          <motion.aside
            initial={{ x: 600, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 600, opacity: 0 }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className={clsx(
              'fixed right-0 top-16 h-[calc(100vh-4rem)] w-full sm:w-[600px]',
              'bg-surface border-l border-border',
              'shadow-2xl z-50 flex flex-col font-sans'
            )}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-border">
              <div className="flex items-center gap-2">
                <div className="p-1.5 bg-accent-soft rounded-lg">
                  <Sparkles className="w-5 h-5 text-info" />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-text-primary">CFO AI</h2>
                  <p className="text-xs text-text-secondary">Asistente Financiero</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {messages.length > 0 && (
                  <button
                    onClick={handleClearHistory}
                    className="text-xs px-2 py-1 rounded-md text-text-secondary hover:bg-surface-alt"
                  >
                    Limpiar
                  </button>
                )}
                <button
                  onClick={onClose}
                  className="p-1.5 rounded-md hover:bg-surface-alt transition-colors"
                  aria-label="Cerrar chat"
                >
                  <X className="w-5 h-5 text-text-secondary" />
                </button>
              </div>
            </div>

            {/* Indicador de conversación activa */}
            {conversationId && messages.length > 0 && (
              <div className="px-4 py-2 bg-accent/10 border-b border-accent/30">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2 text-accent">
                    <span className="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
                    <span className="font-medium">Conversación activa</span>
                    <span className="text-accent">- Recordando contexto</span>
                  </div>
                  <button
                    onClick={handleClearHistory}
                    className="text-accent hover:text-accent-hover font-medium"
                    title="Iniciar nueva conversación"
                  >
                    🔄 Nueva
                  </button>
                </div>
              </div>
            )}

            {/* Messages */}
            <div 
              ref={messagesContainerRef}
              className="flex-1 overflow-y-auto px-2 py-4 space-y-4"
            >
              {messages.length === 0 && (
                <div className="text-center mt-12">
                  <div className="inline-flex p-4 bg-accent-soft rounded-full mb-4">
                    <Sparkles className="w-8 h-8 text-info" />
                  </div>
                  <h3 className="text-lg font-semibold text-text-primary mb-2">
                    ¡Hola! Soy tu CFO AI
                  </h3>
                  <p className="text-sm text-text-secondary mb-6 px-4">
                    Pregúntame lo que quieras sobre tus finanzas. Puedo analizar rentabilidad, 
                    ingresos, gastos y más.
                  </p>
                  
                  {/* Sugerencias iniciales */}
                  <div className="space-y-2 px-2">
                    <p className="text-xs text-text-muted font-medium mb-3">
                      Sugerencias para empezar:
                    </p>
                    {sugerencias.map((sug, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSuggestionClick(sug.text)}
                        className={clsx(
                          'w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left',
                          'bg-surface-alt/50 hover:bg-surface-alt',
                          'border border-border',
                          'transition-all duration-200 hover:shadow-sm'
                        )}
                      >
                        <sug.icon className="w-4 h-4 text-info shrink-0" />
                        <span className="text-sm text-text-primary">{sug.text}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
              
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={clsx(
                    'flex gap-2 group',
                    msg.role === 'user' ? 'justify-end' : 'justify-start'
                  )}
                >
                  {msg.role === 'assistant' && (
                    <div className="w-6 h-6 rounded-full bg-accent-soft flex items-center justify-center shrink-0 mt-1">
                      <Sparkles className="w-3 h-3 text-info" />
                    </div>
                  )}
                  <div
                    className={clsx(
                      'px-3 py-2.5 rounded-2xl text-sm font-sans relative',
                      msg.role === 'user'
                        ? 'bg-accent text-white rounded-tr-sm max-w-[85%]'
                        : 'bg-surface-alt text-text-primary rounded-tl-sm max-w-full'
                    )}
                  >
                    {msg.role === 'assistant' ? (
                      <div className="prose prose-sm max-w-none dark:prose-invert prose-p:my-1 prose-headings:my-2">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                      </div>
                    ) : (
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                    )}
                    
                    {/* Botón Exportar PDF - visible después de cada respuesta */}
                    {msg.role === 'assistant' && msg.backendId && !msg.streaming && msg.content && (
                      <div className="mt-3 pt-3 border-t border-border">
                        <button
                          onClick={() => exportarPDF(msg.backendId)}
                          disabled={exportando === msg.backendId}
                          className={clsx(
                            'flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-sm',
                            'bg-accent hover:bg-accent-hover text-white',
                            'disabled:opacity-50 disabled:cursor-not-allowed',
                            'transition-all duration-200 shadow-sm hover:shadow-md'
                          )}
                        >
                          {exportando === msg.backendId ? (
                            <>
                              <Loader2 className="w-4 h-4 animate-spin" />
                              <span>Generando PDF...</span>
                            </>
                          ) : (
                            <>
                              <FileDown className="w-4 h-4" />
                              <span>📄 Exportar a PDF</span>
                            </>
                          )}
                        </button>
                      </div>
                    )}
                  </div>
                  {msg.role === 'user' && (
                    <div className="w-8 h-8 rounded-full bg-surface-alt flex items-center justify-center shrink-0 text-xs font-medium text-text-primary">
                      {localStorage.getItem('userName')?.[0]?.toUpperCase() || 'U'}
                    </div>
                  )}
                </div>
              ))}
              
              {isTyping && (
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-full bg-accent-soft flex items-center justify-center shrink-0">
                    <Sparkles className="w-4 h-4 text-info" />
                  </div>
                  <div className="px-4 py-3 rounded-2xl bg-surface-alt rounded-tl-sm">
                    <div className="flex gap-1">
                      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce" />
                      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Avisos de límite de mensajes */}
            {mensajesUsuario >= 25 && mensajesUsuario < 27 && (
              <div className="mx-4 mb-2 p-3 bg-warning/10 border border-warning/30 rounded-lg">
                <p className="text-sm text-warning flex items-center gap-2">
                  <span>⚠️</span>
                  <span>Quedan pocos mensajes en esta conversación. Considerá iniciar una nueva para mejor precisión.</span>
                </p>
              </div>
            )}
            
            {mensajesUsuario >= 27 && (
              <div className="mx-4 mb-2 p-3 bg-danger/10 border border-danger/30 rounded-lg">
                <p className="text-sm text-danger flex items-center gap-2 mb-2">
                  <span>🔴</span>
                  <span>Límite de conversación alcanzado. Iniciá una nueva conversación para continuar.</span>
                </p>
                <button
                  onClick={handleClearHistory}
                  className="px-4 py-2 bg-danger-solid hover:bg-danger-solid/90 text-white rounded-lg text-sm font-medium transition-colors"
                >
                  🔄 Nueva conversación
                </button>
              </div>
            )}

            {/* Input */}
            <div className="p-4 border-t border-border bg-surface">
              <div className="flex gap-2 items-end">
                <textarea
                  ref={textareaRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Pregunta lo que quieras..."
                  rows={1}
                  disabled={isTyping}
                  className={clsx(
                    'flex-1 px-4 py-2.5 rounded-xl resize-none',
                    'bg-surface-alt',
                    'text-text-primary text-sm',
                    'placeholder-text-muted',
                    'border border-border',
                    'focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent',
                    'disabled:opacity-50 disabled:cursor-not-allowed',
                    'transition-all duration-200'
                  )}
                  style={{ minHeight: '42px', maxHeight: '120px' }}
                />
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || isTyping}
                  className={clsx(
                    'p-2.5 rounded-xl shrink-0',
                    'bg-accent hover:bg-accent-hover text-white',
                    'disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-accent/90',
                    'transition-all duration-200 hover:shadow-md',
                    'focus:outline-none focus:ring-2 focus:ring-accent focus:ring-offset-2'
                  )}
                  aria-label="Enviar mensaje"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
              <p className="text-xs text-text-muted mt-2 text-center">
                Presiona Enter para enviar, Shift+Enter para nueva línea
              </p>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}

ChatPanel.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
};

export default ChatPanel;

