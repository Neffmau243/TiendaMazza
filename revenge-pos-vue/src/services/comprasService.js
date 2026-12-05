// services/comprasService.js
import api from './api'
import { transactionParams } from '../utils/transactionParams'

export const comprasService = {
  /**
   * Obtener todas las compras
   * GET /api/compras
   */
  async getAll(filtros = null) {
    try {
      const params = transactionParams(filtros || {})
      const response = await api.get('/compras', { params })
      return { success: true, data: response.data.data, pagination: response.data.pagination }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al obtener compras' 
      }
    }
  },

  /**
   * Obtener detalle de una compra
   * GET /api/compras/:id
   */
  async getById(id) {
    try {
      const response = await api.get(`/compras/${id}`)
      return { success: true, data: response.data.data || response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al obtener compra' 
      }
    }
  },

  /**
   * Crear una nueva compra
   * POST /api/compras
   * Body: { proveedor_id, usuario_id, numero_factura, items: [{ producto_id, cantidad, precio_unitario }] }
   */
  async create(data) {
    try {
      const response = await api.post('/compras', data)
      return { success: true, data: response.data.data || response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al crear compra' 
      }
    }
  }
}
