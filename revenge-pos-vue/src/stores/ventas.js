// stores/ventas.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ventasService } from '@/services/ventasService'
import { localDate } from '@/utils/formatters'

export const useVentasStore = defineStore('ventas', () => {
  // State
  const ventas = ref([])
  const loading = ref(false)
  const error = ref(null)
  const currentVenta = ref(null)
  const pagination = ref({ total: 0, monto_total: 0, limite: 25, offset: 0 })
  const resumenHoy = ref({ cantidad: 0, total: 0, ventas: [] })
  const filters = ref({
    fechaInicio: null,
    fechaFin: null,
    metodoPago: null,
    cajero: null
  })

  // Getters
  const ventasDelDia = computed(() => resumenHoy.value)

  const ventasPorMetodoPago = computed(() => {
    const agrupadas = {}
    ventas.value.forEach(venta => {
      const metodo = venta.metodo_pago_nombre || 'Sin especificar'
      if (!agrupadas[metodo]) {
        agrupadas[metodo] = {
          cantidad: 0,
          total: 0
        }
      }
      agrupadas[metodo].cantidad++
      agrupadas[metodo].total += Number(venta.total)
    })
    return agrupadas
  })

  const totalVentas = computed(() => ventas.value.length)

  const montoTotalVentas = computed(() => {
    return ventas.value.reduce((sum, v) => sum + Number(v.total), 0)
  })

  // Actions
  const fetchVentas = async (filtros = null) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await ventasService.getAll(filtros || filters.value)
      if (response.success) {
        ventas.value = response.data
        pagination.value = response.pagination
      } else {
        error.value = response.message
      }
    } catch (err) {
      error.value = err.message
    } finally {
      loading.value = false
    }
  }

  const fetchVentaDetalle = async (id) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await ventasService.getById(id)
      if (response.success) {
        currentVenta.value = response.data
        return { success: true, data: response.data }
      }
      return { success: false, message: response.message }
    } catch (err) {
      return { success: false, message: err.message }
    } finally {
      loading.value = false
    }
  }

  const createVenta = async (data) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await ventasService.create(data)
      if (response.success) {
        await fetchVentasHoy()
        return { success: true, data: response.data }
      }
      return { success: false, message: response.message }
    } catch (err) {
      return { success: false, message: err.message }
    } finally {
      loading.value = false
    }
  }

  const fetchVentasHoy = async () => {
    loading.value = true
    error.value = null
    try {
      const hoy = localDate()
      const response = await ventasService.getAll({ fechaInicio: hoy, fechaFin: hoy, limite: 5 })
      if (!response.success) throw new Error(response.message)
      resumenHoy.value = {
        cantidad: Number(response.pagination.total),
        total: Number(response.pagination.monto_total),
        ventas: response.data
      }
    } catch (err) {
      error.value = err.message
    } finally {
      loading.value = false
    }
  }

  const setFilters = (newFilters) => {
    filters.value = { ...filters.value, ...newFilters }
  }

  const clearFilters = () => {
    filters.value = {
      fechaInicio: null,
      fechaFin: null,
      metodoPago: null,
      cajero: null
    }
  }

  return {
    // State
    ventas,
    loading,
    error,
    currentVenta,
    pagination,
    filters,
    // Getters
    ventasDelDia,
    ventasPorMetodoPago,
    totalVentas,
    montoTotalVentas,
    // Actions
    fetchVentas,
    fetchVentaDetalle,
    createVenta,
    fetchVentasHoy,
    setFilters,
    clearFilters
  }
})
