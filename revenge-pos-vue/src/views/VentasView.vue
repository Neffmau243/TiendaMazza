<!-- views/VentasView.vue -->
<template>
  <div class="ventas">
    <div class="page-header">
      <div class="page-title-group"><h1>Historial de ventas</h1><p>Consulta cada operación y encuentra la boleta que necesitas.</p></div>
    </div>

    <BaseCard>
      <div class="search-bar">
        <BaseInput
          v-model="searchTerm"
          @enter="aplicarFiltros"
          placeholder="Buscar por boleta o cajero..."
          icon="fa-search"
        />
      </div>

      <div class="filters">
        <BaseInput
          v-model="filters.fecha_inicio"
          type="date"
          label="Fecha Inicio"
        />
        <BaseInput
          v-model="filters.fecha_fin"
          type="date"
          label="Fecha Fin"
        />
        <BaseButton
          @click="aplicarFiltros"
          variant="primary"
          icon="fa-search"
        >
          Buscar
        </BaseButton>
      </div>

      <div class="stats">
        <div class="stat-card">
          <span class="stat-label">Total Ventas</span>
          <span class="stat-value">{{ ventasStore.pagination.total }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">Monto Total</span>
          <span class="stat-value">{{ formatCurrency(totalVentas) }}</span>
        </div>
      </div>

      <BaseTable
        :columns="columns"
        :data="filteredVentas"
        :loading="ventasStore.loading"
        empty-text="No hay ventas registradas"
      >
        <template #cell-fecha="{ value }">
          {{ formatDate(value, true) }}
        </template>
        <template #cell-total="{ value }">
          {{ formatCurrency(value) }}
        </template>
        <template #actions="{ row }">
          <div class="action-buttons">
            <button 
              @click="verDetalle(row)"
              class="btn-icon btn-view"
              title="Ver detalle" aria-label="Ver detalle del registro"
            >
              <i class="fas fa-eye"></i>
            </button>
          </div>
        </template>
      </BaseTable>
      <PaginationControls :page="page" :total="Number(ventasStore.pagination.total)" :loading="ventasStore.loading" @change="loadPage" />
      <p v-if="ventasStore.error" role="alert">{{ ventasStore.error }}</p>
    </BaseCard>

    <!-- Modal de detalle -->
    <BaseModal
      :show="modal.isOpen.value"
      title="Detalle de Venta"
      @close="modal.close()"
      size="large"
    >
      <div v-if="modal.data.value" class="venta-detalle">
        <div class="detalle-header">
          <div class="detalle-info">
            <p><strong>Boleta:</strong> {{ modal.data.value.numero_boleta }}</p>
            <p><strong>Fecha:</strong> {{ formatDate(modal.data.value.fecha, true) }}</p>
            <p><strong>Cajero:</strong> {{ modal.data.value.cajero_nombre }}</p>
            <p><strong>Método de Pago:</strong> {{ modal.data.value.metodo_pago_nombre }}</p>
          </div>
        </div>

        <h3>Productos</h3>
        <BaseTable
          :columns="detalleColumns"
          :data="modal.data.value.detalles || []"
        >
          <template #cell-precio_unitario="{ value }">
            {{ formatCurrency(value) }}
          </template>
          <template #cell-subtotal="{ row }">
            {{ formatCurrency(row.subtotal) }}
          </template>
        </BaseTable>

        <div class="detalle-totales">
          <div class="total-row">
            <span>Subtotal:</span>
            <span>{{ formatCurrency(modal.data.value.subtotal) }}</span>
          </div>
          <div class="total-row">
            <span>IGV (18%):</span>
            <span>{{ formatCurrency(modal.data.value.impuestos || (modal.data.value.subtotal - (modal.data.value.descuento || 0)) * 0.18) }}</span>
          </div>
          <div class="total-row total">
            <span>Total:</span>
            <span>{{ formatCurrency(modal.data.value.total) }}</span>
          </div>
        </div>
      </div>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useVentasStore } from '@/stores/ventas'
import { useModal } from '@/composables/useModal'
import { formatCurrency, formatDate } from '@/utils/formatters'
import BaseCard from '@/components/common/BaseCard.vue'
import BaseTable from '@/components/common/BaseTable.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import PaginationControls from '@/components/common/PaginationControls.vue'

const ventasStore = useVentasStore()
const modal = useModal()

const searchTerm = ref('')
const page = ref(1)
const appliedFilters = ref({})
const filters = ref({
  fecha_inicio: '',
  fecha_fin: ''
})

const columns = [
  { key: 'numero_boleta', label: 'Boleta' },
  { key: 'fecha', label: 'Fecha' },
  { key: 'cajero_nombre', label: 'Cajero' },
  { key: 'metodo_pago_nombre', label: 'Método de pago' },
  { key: 'total', label: 'Total', align: 'text-right' }
]

const detalleColumns = [
  { key: 'producto_nombre', label: 'Producto' },
  { key: 'cantidad', label: 'Cantidad' },
  { key: 'precio_unitario', label: 'Precio Unit.' },
  { key: 'subtotal', label: 'Subtotal' }
]

const filteredVentas = computed(() => ventasStore.ventas)
const totalVentas = computed(() => Number(ventasStore.pagination.monto_total))

const loadPage = async (value) => {
  page.value = value
  await ventasStore.fetchVentas({ ...appliedFilters.value, limite: 25, offset: (value - 1) * 25 })
}

const aplicarFiltros = () => {
  appliedFilters.value = { ...filters.value, buscar: searchTerm.value.trim() }
  loadPage(1)
}

const verDetalle = async (venta) => {
  const result = await ventasStore.fetchVentaDetalle(venta.id)
  if (result.success) {
    modal.open(result.data)
  }
}

onMounted(() => {
  aplicarFiltros()
})
</script>
