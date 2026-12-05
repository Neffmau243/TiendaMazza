<!-- views/ProductosView.vue -->
<template>
  <div class="productos">
    <div class="page-header">
      <div class="page-title-group"><h1>Productos</h1><p>Tu catálogo, precios y existencias en un solo lugar.</p></div>
      <BaseButton
        v-if="canEdit"
        @click="openModal('create')"
        variant="primary"
        icon="fa-plus"
      >
        Nuevo producto
      </BaseButton>
    </div>

    <BaseCard>
      <div class="filters">
        <BaseInput
          v-model="searchTerm"
          placeholder="Buscar productos..."
          icon="fa-search"
        />
        <label><span class="sr-only">Filtrar por categoría</span><select v-model="categoryFilter" class="form-select"><option value="">Todas las categorías</option><option v-for="category in categorias" :key="category.id" :value="category.id">{{ category.nombre }}</option></select></label>
      </div>
      <div class="inventory-filter-tabs" aria-label="Filtrar existencias"><button v-for="filter in [{value:'todos',label:'Todos los productos'},{value:'bajo',label:'Stock bajo'},{value:'agotado',label:'Agotados'}]" :key="filter.value" :aria-pressed="stockFilter===filter.value" :class="{active:stockFilter===filter.value}" @click="stockFilter=filter.value">{{ filter.label }}</button></div>
      <BaseTable
        :columns="columns"
        :data="visibleProducts"
        :loading="productosStore.loading"
        empty-text="No hay productos registrados"
      >
        <template #cell-precio_venta="{ value }">
          {{ formatCurrency(value) }}
        </template>
        <template #cell-stock="{ value, row }">
          <span :class="{ 'stock-bajo': value < row.stock_minimo }">
            {{ value }}
          </span>
        </template>
        <template #cell-estado_nombre="{ value }">
          <span :class="['badge', value?.toLowerCase().trim() === 'activo' ? 'badge-success' : 'badge-danger']">
            {{ value }}
          </span>
        </template>
        <template #actions="{ row }">
          <div class="action-buttons" v-if="canEdit">
            <button 
              @click="openModal('edit', row)"
              class="btn-icon btn-edit"
              title="Editar" aria-label="Editar registro"
            >
              <i class="fas fa-edit"></i>
            </button>
            <button 
              @click="deleteProducto(row.id)"
              class="btn-icon btn-delete"
              title="Eliminar" aria-label="Eliminar registro"
            >
              <i class="fas fa-trash"></i>
            </button>
          </div>
          <span v-else class="text-muted">Solo lectura</span>
        </template>
      </BaseTable>
      <PaginationControls :page="currentPage" :total="filteredProductos.length" :page-size="12" :loading="productosStore.loading" @change="currentPage=$event" />
    </BaseCard>

    <!-- Modal para crear/editar producto -->
    <BaseModal
      :show="modal.isOpen.value"
      :title="modal.data.value ? 'Editar Producto' : 'Nuevo producto'"
      @close="closeModal"
    >
      <form @submit.prevent="saveProducto">
        <div class="form-row">
          <BaseInput
            v-model="form.values.codigo_barras"
            label="Código de Barras"
            :error="form.errors.codigo_barras"
            required
          />
          <BarcodeScanner @code-scanned="onCodeScanned" />
        </div>
        <BaseInput
          v-model="form.values.nombre"
          label="Nombre"
          :error="form.errors.nombre"
          required
        />
        <BaseInput
          v-model="form.values.descripcion"
          label="Descripción"
        />
        <div class="form-group">
          <label for="product-category">Categoría</label>
          <select id="product-category" v-model="form.values.categoria_id" class="form-select">
            <option value="">Seleccionar...</option>
            <option 
              v-for="categoria in categorias" 
              :key="categoria.id" 
              :value="categoria.id"
            >
              {{ categoria.nombre }}
            </option>
          </select>
        </div>
        <BaseInput
          v-model="form.values.precio_compra"
          type="number"
          step="0.01"
          label="Precio de Compra"
          :error="form.errors.precio_compra"
          required
        />
        <BaseInput
          v-model="form.values.precio_venta"
          type="number"
          step="0.01"
          label="Precio de Venta"
          :error="form.errors.precio_venta"
          required
        />
        <BaseInput
          v-model="form.values.stock"
          type="number"
          label="Stock Actual"
          :error="form.errors.stock"
          required
        />
        <BaseInput
          v-model="form.values.stock_minimo"
          type="number"
          label="Stock Mínimo"
          :error="form.errors.stock_minimo"
          required
        />
      </form>
      
      <template #footer>
        <BaseButton @click="closeModal" variant="secondary">
          Cancelar
        </BaseButton>
        <BaseButton
          @click="saveProducto"
          variant="primary"
          :loading="saving"
        >
          {{ modal.data.value ? 'Actualizar' : 'Crear' }}
        </BaseButton>
      </template>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { filterProducts } from '@/utils/catalog'
import PaginationControls from '@/components/common/PaginationControls.vue'
import { useProductosStore } from '@/stores/productos'
import { useCategoriasStore } from '@/stores/categorias'
import { useAuthStore } from '@/stores/auth'
import { useModal } from '@/composables/useModal'
import { useForm } from '@/composables/useForm'
import { useToast } from '@/composables/useToast'
import { validateRequired, validatePositiveNumber } from '@/utils/validators'
import { formatCurrency } from '@/utils/formatters'
import BaseCard from '@/components/common/BaseCard.vue'
import BaseTable from '@/components/common/BaseTable.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import BarcodeScanner from '@/components/ventas/BarcodeScanner.vue'

const productosStore = useProductosStore()
const categoriasStore = useCategoriasStore()
const authStore = useAuthStore()
const modal = useModal()
const toast = useToast()

const searchTerm = ref('')
const route=useRoute()
const stockFilter=ref(route.query.stock || 'todos')
const categoryFilter=ref('')
const currentPage=ref(1)
const saving = ref(false)
const categorias = ref([])

// Función para manejar código escaneado
const onCodeScanned = (code) => {
  form.values.codigo_barras = code
  toast.success(`Código escaneado: ${code}`)
}

// Verificar si el usuario puede editar (Admin o Almacenero)
const canEdit = computed(() => {
  const rolId = authStore.user?.rol_id
  return rolId === 1 || rolId === 3 // 1: Admin, 3: Almacenero
})

const columns = [
  { key: 'codigo_barras', label: 'Código' },
  { key: 'nombre', label: 'Nombre' },
  { key: 'categoria_nombre', label: 'Categoría' },
  { key: 'precio_venta', label: 'Precio' },
  { key: 'stock', label: 'Stock' },
  { key: 'estado_nombre', label: 'Estado' }
]

const form = useForm(
  {
    codigo_barras: '',
    nombre: '',
    descripcion: '',
    categoria_id: 1,
    precio_compra: '',
    precio_venta: '',
    stock: '',
    stock_minimo: ''
  },
  {
    codigo_barras: [(v) => validateRequired(v, 'El código de barras')],
    nombre: [(v) => validateRequired(v, 'El nombre')],
    precio_compra: [(v) => validatePositiveNumber(v, 'El precio de compra')],
    precio_venta: [(v) => validatePositiveNumber(v, 'El precio de venta')],
    stock: [(v) => Number.isInteger(Number(v)) && Number(v)>=0 || 'El stock debe ser un entero no negativo'],
    stock_minimo: [(v) => Number.isInteger(Number(v)) && Number(v)>=0 || 'El stock mínimo debe ser un entero no negativo']
  }
)

const filteredProductos = computed(()=>filterProducts(productosStore.productos,searchTerm.value,categoryFilter.value,stockFilter.value))
const visibleProducts=computed(()=>filteredProductos.value.slice((currentPage.value-1)*12,currentPage.value*12))
watch([searchTerm,stockFilter,categoryFilter],()=>{currentPage.value=1})
watch(()=>route.query.stock,value=>{stockFilter.value=value || 'todos'})

const openModal = (mode, data = null) => {
  if (data) {
    form.setValues(data)
  } else {
    form.reset()
  }
  modal.open(data)
}

const closeModal = () => {
  modal.close()
  form.reset()
}

const saveProducto = async () => {
  if (!form.validate()) return

  saving.value = true
  
  // Convertir valores numéricos de string a número
  const productData = {
    ...form.values,
    categoria_id: parseInt(form.values.categoria_id),
    precio_compra: parseFloat(form.values.precio_compra),
    precio_venta: parseFloat(form.values.precio_venta),
    stock: parseInt(form.values.stock),
    stock_minimo: parseInt(form.values.stock_minimo),
    created_by: authStore.user?.id  // Agregar el ID del usuario actual
  }
  
  const result = modal.data.value
    ? await productosStore.updateProducto(modal.data.value.id, productData)
    : await productosStore.createProducto(productData)

  if (result.success) {
    toast.success(modal.data.value ? 'Producto actualizado' : 'Producto creado')
    await productosStore.fetchProductos()
    closeModal()
  } else {
    toast.error(result.message || 'Error al guardar el producto')
  }

  saving.value = false
}

const deleteProducto = async (id) => {
  if (!confirm('¿Está seguro de eliminar este producto?')) return

  const result = await productosStore.deleteProducto(id)
  
  if (result.success) {
    toast.success('Producto eliminado')
    await productosStore.fetchProductos()
  } else {
    toast.error(result.message || 'Error al eliminar el producto')
  }
}

onMounted(async () => {
  await productosStore.fetchProductos()
  await categoriasStore.fetchCategorias()
  categorias.value = categoriasStore.categorias
})
</script>
