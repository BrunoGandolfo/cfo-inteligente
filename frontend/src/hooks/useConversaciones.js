import { useCallback, useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import axiosClient from '../services/api/axiosClient';
import { mensajesDesdeServidor } from '../utils/conversaciones';

/**
 * Historial del CFO AI del usuario actual (el backend solo devuelve las
 * propias). Listar, abrir una con sus mensajes y borrar (soft delete).
 */
export function useConversaciones({ cargarAlIniciar = true } = {}) {
  const [conversaciones, setConversaciones] = useState([]);
  const [loading, setLoading] = useState(cargarAlIniciar);

  const recargar = useCallback(async () => {
    try {
      const { data } = await axiosClient.get('/api/cfo/conversaciones');
      setConversaciones(data || []);
    } catch {
      setConversaciones([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { if (cargarAlIniciar) recargar(); }, [recargar, cargarAlIniciar]);

  /** Devuelve los mensajes de una conversación listos para pantalla, o null. */
  const abrir = useCallback(async (id) => {
    try {
      const { data } = await axiosClient.get(`/api/cfo/conversaciones/${id}`);
      return mensajesDesdeServidor(data?.mensajes);
    } catch {
      toast.error('No se pudo abrir la conversación');
      return null;
    }
  }, []);

  /** Borra (soft delete en el backend). true si salió bien. */
  const eliminar = useCallback(async (id) => {
    try {
      await axiosClient.delete(`/api/cfo/conversaciones/${id}`);
      setConversaciones((prev) => prev.filter((c) => c.id !== id));
      return true;
    } catch {
      toast.error('No se pudo borrar la conversación');
      return false;
    }
  }, []);

  return { conversaciones, loading, recargar, abrir, eliminar };
}

export default useConversaciones;
