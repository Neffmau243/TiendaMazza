<!-- views/UsuariosView.vue -->
<template>
  <div class="usuarios">
    <div class="page-header">
      <div class="page-title-group"><h1>Equipo</h1><p>Personas y permisos de tu espacio de trabajo.</p></div>
      <BaseButton
        @click="openModal('create')"
        variant="primary"
        icon="fa-plus"
      >
        Nuevo integrante
      </BaseButton>
    </div>

    <BaseCard>
      <BaseTable
        :columns="columns"
        :data="usuariosStore.usuarios"
        :loading="usuariosStore.loading"
        empty-text="No hay usuarios registrados"
      >
        <template #cell-estado_nombre="{ value }">
          <span :class="['badge', value?.toLowerCase().trim() === 'activo' ? 'badge-success' : 'badge-danger']">
            {{ value }}
          </span>
        </template>
        <template #actions="{ row }">
          <div class="action-buttons">
            <button 
              @click="openModal('edit', row)"
              class="btn-icon btn-edit"
              title="Editar" aria-label="Editar registro"
            >
              <i class="fas fa-edit"></i>
            </button>
            <button 
              @click="deleteUsuario(row.id)"
              class="btn-icon btn-delete"
              title="Eliminar" aria-label="Eliminar registro"
            >
              <i class="fas fa-trash"></i>
            </button>
          </div>
        </template>
      </BaseTable>
    </BaseCard>

    <!-- Modal -->
    <BaseModal
      :show="modal.isOpen.value"
      :title="modal.data.value ? 'Editar Usuario' : 'Nuevo integrante'"
      @close="closeModal"
    >
      <form @submit.prevent="saveUsuario">
        <BaseInput
          v-model="form.values.nombre"
          label="Nombre Completo"
          :error="form.errors.nombre"
          required
        />
        <BaseInput
          v-model="form.values.email"
          type="email"
          label="Email"
          :error="form.errors.email"
          required
        />
        <BaseInput
          v-model="form.values.usuario"
          label="Usuario"
          :error="form.errors.usuario"
          required
        />
        <BaseInput
          v-if="!modal.data.value"
          v-model="form.values.password"
          type="password"
          label="Contraseña"
          :error="form.errors.password"
          required
        />
        <div v-if="modal.data.value" class="form-group">
          <label class="checkbox-label">
            <input type="checkbox" v-model="cambiarPassword" />
            Cambiar contraseña
          </label>
        </div>
        <BaseInput
          v-if="modal.data.value && cambiarPassword"
          v-model="form.values.password"
          type="password"
          label="Nueva Contraseña"
          :error="form.errors.password"
          placeholder="Ingresa la nueva contraseña"
        />
        <div class="form-group">
          <label for="user-role">Rol</label>
          <select id="user-role" v-model="form.values.rol_id" class="form-select">
            <option value="1">Administrador</option>
            <option value="2">Cajero</option>
          </select>
        </div>
      </form>
      
      <template #footer>
        <BaseButton @click="closeModal" variant="secondary">
          Cancelar
        </BaseButton>
        <BaseButton
          @click="saveUsuario"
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
import { ref, onMounted } from 'vue'
import { useUsuariosStore } from '@/stores/usuarios'
import { useAuthStore } from '@/stores/auth'
import { useModal } from '@/composables/useModal'
import { useForm } from '@/composables/useForm'
import { useToast } from '@/composables/useToast'
import { validateRequired, validateEmail } from '@/utils/validators'
import BaseCard from '@/components/common/BaseCard.vue'
import BaseTable from '@/components/common/BaseTable.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseModal from '@/components/common/BaseModal.vue'

const usuariosStore = useUsuariosStore()
const authStore = useAuthStore()
const modal = useModal()
const toast = useToast()

const saving = ref(false)
const cambiarPassword = ref(false)

const columns = [
  { key: 'nombre', label: 'Nombre' },
  { key: 'email', label: 'Email' },
  { key: 'rol_nombre', label: 'Rol' },
  { key: 'estado_nombre', label: 'Estado' }
]

const form = useForm(
  {
    nombre: '',
    email: '',
    usuario: '',
    password: '',
    rol_id: '2'
  },
  {
    nombre: [(v) => validateRequired(v, 'El nombre')],
    email: [(v) => validateEmail(v)],
    password: [(v) => (!modal.data.value || cambiarPassword.value) ? (v && v.length >= 6 ? true : 'La contraseña debe tener al menos 6 caracteres') : true]
  }
)

const openModal = (mode, data = null) => {
  cambiarPassword.value = false
  if (data) {
    form.setValues({
      nombre: data.nombre,
      email: data.email,
      usuario: data.usuario,
      rol_id: data.rol_id.toString(),
      password: ''
    })
  } else {
    form.reset()
  }
  modal.open(data)
}

const closeModal = () => {
  modal.close()
  form.reset()
}

const saveUsuario = async () => {
  if (!form.validate()) return

  saving.value = true
  
  // Si es edición, incluir password solo si se marcó cambiar contraseña
  const usuarioData = modal.data.value 
    ? {
        nombre: form.values.nombre,
        email: form.values.email,
        usuario: form.values.usuario,
        rol_id: parseInt(form.values.rol_id),
        ...(cambiarPassword.value && form.values.password ? { password: form.values.password } : {})
      }
    : {
        ...form.values,
        rol_id: parseInt(form.values.rol_id),
        created_by: authStore.user?.id
      }
  
  const result = modal.data.value
    ? await usuariosStore.updateUsuario(modal.data.value.id, usuarioData)
    : await usuariosStore.createUsuario(usuarioData)

  if (result.success) {
    toast.success(modal.data.value ? 'Usuario actualizado' : 'Usuario creado')
    
    // Si se editó el usuario logueado, actualizar el authStore
    if (modal.data.value && modal.data.value.id === authStore.user?.id) {
      authStore.updateUserData(usuarioData)
    }
    
    await usuariosStore.fetchUsuarios()
    closeModal()
  } else {
    toast.error(result.message || 'Error al guardar el usuario')
  }

  saving.value = false
}

const deleteUsuario = async (id) => {
  if (!confirm('¿Está seguro de eliminar este usuario?')) return

  const result = await usuariosStore.deleteUsuario(id)
  
  if (result.success) {
    toast.success('Usuario eliminado')
    await usuariosStore.fetchUsuarios()
  } else {
    toast.error(result.message || 'Error al eliminar el usuario')
  }
}

onMounted(() => {
  usuariosStore.fetchUsuarios()
})
</script>
