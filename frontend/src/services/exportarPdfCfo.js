import toast from 'react-hot-toast';
import axiosClient from './api/axiosClient';

/** Descarga en PDF una respuesta guardada del CFO AI (el backend valida que sea del usuario). */
export async function exportarPdfCfo(mensajeId) {
  try {
    const response = await axiosClient.post('/api/cfo/export-pdf', { mensaje_id: mensajeId }, { responseType: 'blob' });
    const url = window.URL.createObjectURL(response.data);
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
    toast.error('No se pudo exportar el PDF');
  }
}

export default exportarPdfCfo;
