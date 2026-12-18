import { format } from 'date-fns';
import toast from 'react-hot-toast';
import axiosClient from './api/axiosClient';

/** Descarga el Excel de operaciones del período (mismo endpoint que usaba el encabezado). */
export async function exportarExcel(desde, hasta) {
  try {
    const params = new URLSearchParams({ fecha_desde: format(desde, 'yyyy-MM-dd'), fecha_hasta: format(hasta, 'yyyy-MM-dd') });
    const response = await axiosClient.get(`/api/operaciones/export-excel?${params.toString()}`, { responseType: 'blob' });
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const disposition = response.headers['content-disposition'];
    a.download = disposition ? disposition.split('filename=')[1]?.replace(/"/g, '') : `operaciones_${format(new Date(), 'yyyy-MM-dd')}.xlsx`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
    toast.success('Excel descargado');
  } catch (error) {
    console.error('Error exportando Excel:', error);
    toast.error('Error al exportar Excel');
  }
}
export default exportarExcel;
