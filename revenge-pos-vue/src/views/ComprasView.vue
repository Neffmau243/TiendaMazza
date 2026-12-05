<!-- views/ComprasView.vue -->
<template>
  <div class="compras">
    <div class="page-header">
      <div class="page-title-group"><h1>Compras</h1><p>Registra tus compras y mantén el inventario al día.</p></div>
      <BaseButton
        @click="openModal('create')"
        variant="primary"
        icon="fa-plus"
      >
        Nueva compra
      </BaseButton>
    </div>

    <BaseCard>
      <div class="search-bar">
        <BaseInput
          v-model="searchTerm"
          @enter="aplicarFiltros"
          placeholder="Buscar por factura o proveedor..."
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

      <BaseTable
        :columns="columns"
        :data="filteredCompras"
        :loading="loading"
        empty-text="No hay compras registradas"
      >
        <template #cell-fecha="{ value }">
          {{ formatDate(value) }}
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
      <PaginationControls :page="page" :total="pagination.total" :loading="loading" @change="loadPage" />
    </BaseCard>

    <!-- Modal de Detalle -->
    <BaseModal
      :show="modalDetalle"
      title="Detalle de Compra"
      @close="cerrarDetalle"
      size="large"
    >
      <div v-if="detalleCompra" class="detalle-compra">
        <div class="info-grid">
          <div class="info-card">
            <label>Número de Factura</label>
            <span>{{ detalleCompra.numero_factura }}</span>
          </div>
          <div class="info-card">
            <label>Fecha</label>
            <span>{{ formatDate(detalleCompra.fecha) }}</span>
          </div>
          <div class="info-card">
            <label for="purchase-provider">Proveedor</label>
            <span>{{ detalleCompra.proveedor_nombre }}</span>
          </div>
        </div>

        <div class="productos-detalle">
          <h3>Productos Comprados</h3>
          <div class="productos-list-detalle">
            <div
              v-for="item in detalleCompra.detalles"
              :key="item.id"
              class="producto-detalle-item"
            >
              {{ item.producto_nombre }} · {{ item.cantidad }} × {{ formatCurrency(item.precio_unitario) }}
            </div>
          </div>
        </div>

        <div class="resumen-financiero">
          <h3>Resumen</h3>
          <div class="resumen-grid">
            <div class="resumen-item">
              <span class="resumen-label">Subtotal</span>
              <span class="resumen-valor">{{ formatCurrency(detalleCompra.subtotal) }}</span>
            </div>
            <div class="resumen-item">
              <span class="resumen-label">Impuestos (IGV 18%)</span>
              <span class="resumen-valor">{{ formatCurrency(detalleCompra.impuestos) }}</span>
            </div>
            <div class="resumen-item resumen-total">
              <span class="resumen-label">Total</span>
              <span class="resumen-valor">{{ formatCurrency(detalleCompra.total) }}</span>
            </div>
          </div>
        </div>

        <div v-if="detalleCompra.observaciones" class="observaciones">
          <label>Observaciones</label>
          <p>{{ detalleCompra.observaciones }}</p>
        </div>
      </div>

      <template #footer>
        <BaseButton @click="cerrarDetalle" variant="secondary">
          Cerrar
        </BaseButton>
      </template>
    </BaseModal>

    <!-- Modal de Nueva compra -->
    <BaseModal
      :show="modal.isOpen.value"
      title="Nueva compra"
      @close="closeModal"
      size="large"
    >
      <div class="compra-form">
        <div class="form-row">
          <div class="form-group">
            <label for="purchase-provider">Proveedor</label>
            <select id="purchase-provider" v-model="form.values.proveedor_id" class="form-select">
              <option value="">Seleccionar...</option>
              <option
                v-for="proveedor in proveedores"
                :key="proveedor.id"
                :value="proveedor.id"
              >
                {{ proveedor.nombre }}
              </option>
            </select>
          </div>
          <BaseInput
            v-model="form.values.numero_factura"
            label="Número de Factura"
            required
          />
        </div>

        <h3>Productos</h3>
        <div class="productos-section">
          <div class="producto-search">
            <BaseInput
              v-model="productoSearch"
              placeholder="Buscar producto..."
              icon="fa-search"
            />
          </div>

          <p v-if="searching">Buscando productos…</p>
          <p v-else-if="searchError" role="alert">{{ searchError }}</p>
          <ul v-else-if="productResults.length" class="product-results" aria-label="Productos encontrados">
            <li v-for="product in productResults" :key="product.id">
              <button type="button" class="btn btn-secondary" @click="addProduct(product)">
                Añadir {{ product.nombre }} · {{ formatCurrency(product.precio_compra) }}
              </button>
            </li>
          </ul>
          <p v-else-if="productoSearch.trim().length >= 2">No se encontraron productos.</p>
          <div class="productos-list">
            <div
              v-for="item in form.values.items"
              :key="item.producto_id"
              class="producto-item"
            >
              <span>{{ item.nombre }}</span>
              <BaseInput
                v-model="item.cantidad"
                type="number"
                label="Cantidad"
                placeholder="Cantidad"
                min="1"
              />
              <BaseInput
                v-model="item.precio_unitario"
                type="number"
                step="0.01"
                label="Precio unitario"
                placeholder="Precio"
                min="0"
              />
              <button :aria-label="`Quitar ${item.nombre} de la compra`" @click="removeProducto(item.producto_id)" class="btn-remove">
                <i class="fas fa-trash"></i>
              </button>
            </div>
          </div>

          <div class="total-compra">
            <p>Subtotal: {{ formatCurrency(totalCompra) }} · IGV (18%): {{ formatCurrency(Math.round(totalCompra * 18) / 100) }}</p>
            <strong>Total: {{ formatCurrency(Math.round(totalCompra * 118) / 100) }}</strong>
          </div>
        </div>
      </div>

      <template #footer>
        <BaseButton @click="closeModal" variant="secondary">
          Cancelar
        </BaseButton>
        <BaseButton
          @click="saveCompra"
          variant="primary"
          :loading="saving"
        >
          Registrar Compra
        </BaseButton>
      </template>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useProveedoresStore } from '@/stores/proveedores'
import { useAuthStore } from '@/stores/auth'
import { comprasService } from '@/services/comprasService'
import { productosService } from '@/services/productosService'
import { useModal } from '@/composables/useModal'
import { useForm } from '@/composables/useForm'
import { useToast } from '@/composables/useToast'
import { formatCurrency, formatDate } from '@/utils/formatters'
import BaseCard from '@/components/common/BaseCard.vue'
import BaseTable from '@/components/common/BaseTable.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import PaginationControls from '@/components/common/PaginationControls.vue'

const proveedoresStore = useProveedoresStore()
const authStore = useAuthStore()
const modal = useModal()
const toast = useToast()

const compras = ref([])
const proveedores = ref([])
const loading = ref(false)
const saving = ref(false)
const productoSearch = ref('')
const productResults = ref([])
const searching = ref(false)
const searchError = ref('')
const page = ref(1)
const pagination = ref({ total: 0 })
const appliedFilters = ref({})

watch(productoSearch, (query, _, onCleanup) => {
  productResults.value = []
  searchError.value = ''
  if (query.trim().length < 2) {
    searching.value = false
    return
  }
  const controller = new AbortController()
  searching.value = true
  const timer = setTimeout(async () => {
    try {
      const results = await productosService.buscarPorNombre(query.trim(), controller.signal)
      if (!controller.signal.aborted) productResults.value = results
    } catch (error) {
      if (!controller.signal.aborted) searchError.value = 'No se pudieron buscar los productos'
    } finally {
      if (!controller.signal.aborted) searching.value = false
    }
  }, 250)
  onCleanup(() => { clearTimeout(timer); controller.abort() })
})

const addProduct = (product) => {
  const existing = form.values.items.find(item => item.producto_id === product.id)
  if (existing) existing.cantidad = Number(existing.cantidad) + 1
  else form.values.items.push({ producto_id: product.id, nombre: product.nombre, cantidad: 1, precio_unitario: Number(product.precio_compra) })
  productoSearch.value = ''
}

const searchTerm = ref('')

const filters = ref({
  fecha_inicio: '',
  fecha_fin: ''
})

const columns = [
  { key: 'numero_factura', label: 'Factura' },
  { key: 'fecha', label: 'Fecha' },
  { key: 'proveedor_nombre', label: 'Proveedor' },
  { key: 'total', label: 'Total', align: 'text-right' }
]

const form = useForm({
  proveedor_id: '',
  numero_factura: '',
  items: []
})

const filteredCompras = computed(() => compras.value)

const totalCompra = computed(() => {
  return form.values.items.reduce((sum, item) => {
    return sum + (parseFloat(item.cantidad) * parseFloat(item.precio_unitario || 0))
  }, 0)
})

const openModal = () => {
  form.reset()
  form.values.items = []
  productoSearch.value = ''
  modal.open()
}

const closeModal = () => {
  modal.close()
  productoSearch.value = ''
  form.reset()
}

const loadCompras = async () => {
  loading.value = true
  try {
    const response = await comprasService.getAll({ ...appliedFilters.value, limite: 25, offset: (page.value - 1) * 25 })
    if (response.success) {
      compras.value = response.data
      pagination.value = response.pagination
    } else {
      toast.error(response.message || 'Error al cargar compras')
    }
  } catch (error) {
    toast.error('Error al cargar compras')
  } finally {
    loading.value = false
  }
}

const loadPage = (value) => {
  page.value = value
  loadCompras()
}

const aplicarFiltros = () => {
  appliedFilters.value = { ...filters.value, buscar: searchTerm.value.trim() }
  loadPage(1)
}

const detalleCompra = ref(null)
const modalDetalle = ref(false)

const verDetalle = async (compra) => {
  try {
    const response = await comprasService.getById(compra.id)
    if (response.success) {
      detalleCompra.value = response.data
      modalDetalle.value = true
    } else {
      toast.error(response.message || 'Error al cargar detalle')
    }
  } catch (error) {
    toast.error('Error al cargar detalle de compra')
  }
}

const cerrarDetalle = () => {
  modalDetalle.value = false
  detalleCompra.value = null
}

const removeProducto = (productoId) => {
  form.values.items = form.values.items.filter(item => item.producto_id !== productoId)
}

const saveCompra = async () => {
  if (!form.values.proveedor_id) {
    toast.error('Seleccione un proveedor')
    return
  }

  if (form.values.items.length === 0) {
    toast.error('Agregue al menos un producto')
    return
  }

  if (form.values.items.some(item => !Number.isInteger(Number(item.cantidad)) || Number(item.cantidad) <= 0 || !Number.isFinite(Number(item.precio_unitario)) || Number(item.precio_unitario) < 0)) {
    toast.error('Revisa las cantidades y precios de los productos')
    return
  }
  saving.value = true

  const compraData = {
    ...form.values,
    items: form.values.items.map(item => ({ producto_id: item.producto_id, cantidad: Number(item.cantidad), precio_unitario: Number(item.precio_unitario) })),
    usuario_id: authStore.user?.id  // Agregar el ID del usuario actual
  }

  const result = await comprasService.create(compraData)

  if (result.success) {
    toast.success('Compra registrada exitosamente')
    await loadCompras()
    closeModal()
  } else {
    toast.error(result.message || 'Error al registrar la compra')
  }

  saving.value = false
}

onMounted(async () => {
  await proveedoresStore.fetchProveedores()
  proveedores.value = proveedoresStore.proveedores
  await loadCompras()
})
</script>
