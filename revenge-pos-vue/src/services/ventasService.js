// services/ventasService.js
import api from './api'
import { transactionParams } from '../utils/transactionParams'

export const ventasService = {
  /**
   * Obtener todas las ventas con filtros opcionales
   * GET /api/ventas
   */
  async getAll(filtros = null) {
    try {
      const params = transactionParams(filtros || {})
      const response = await api.get('/ventas', { params })
      return { success: true, data: response.data.data, pagination: response.data.pagination }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al obtener ventas' 
      }
    }
  },

  /**
   * Obtener detalle de una venta
   * GET /api/ventas/:id
   */
  async getById(id) {
    try {
      const response = await api.get(`/ventas/${id}`)
      return { success: true, data: response.data.data || response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al obtener venta' 
      }
    }
  },

  /**
   * Crear una nueva venta
   * POST /api/ventas
   * Body: { cajero_id, metodo_pago_id, items: [{ producto_id, cantidad, precio_unitario }] }
   */
  async create(data) {
    try {
      const response = await api.post('/ventas', data)
      return { success: true, data: response.data.data || response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || 'Error al crear venta' 
      }
    }
  }
}
