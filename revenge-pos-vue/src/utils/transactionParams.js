export function transactionParams(filters = {}) {
  return {
    fecha_inicio: filters.fechaInicio || filters.fecha_inicio || undefined,
    fecha_fin: filters.fechaFin || filters.fecha_fin || undefined,
    buscar: filters.buscar || undefined,
    limite: filters.limite || 25,
    offset: filters.offset || 0,
    metodo_pago: filters.metodoPago || undefined,
    cajero: filters.cajero || undefined,
    proveedor: filters.proveedor || undefined
  }
}
