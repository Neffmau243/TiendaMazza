<!-- components/common/Toast.vue -->
<template>
  <div role="status" class="toast" :class="[`toast-${type}`, { 'toast-show': show }]">
    <div class="toast-icon">
      <i :class="iconClass"></i>
    </div>
    <div class="toast-content">
      <p class="toast-message">{{ message }}</p>
    </div>
    <button aria-label="Cerrar aviso" class="toast-close" @click="$emit('close')">
      <i class="fas fa-times"></i>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  message: {
    type: String,
    required: true
  },
  type: {
    type: String,
    default: 'info',
    validator: (value) => ['success', 'error', 'warning', 'info'].includes(value)
  },
  show: {
    type: Boolean,
    default: true
  }
})

defineEmits(['close'])

const iconClass = computed(() => {
  const icons = {
    success: 'fas fa-check-circle',
    error: 'fas fa-exclamation-circle',
    warning: 'fas fa-exclamation-triangle',
    info: 'fas fa-info-circle'
  }
  return icons[props.type]
})
</script>

<style scoped>
.toast{display:flex;align-items:center;gap:12px;max-width:390px;padding:14px 16px;background:#fff;border:1px solid var(--color-border);border-radius:10px;box-shadow:var(--shadow-lg);margin-bottom:8px;font-size:12px}.toast-icon{font-size:16px;color:var(--color-success)}.toast-error .toast-icon{color:var(--color-danger)}.toast-warning .toast-icon{color:var(--color-warning)}.toast-info .toast-icon{color:var(--color-info)}.toast-content{flex:1;min-width:0}.toast-message{line-height:1.6}.toast-close{display:grid;place-items:center;width:32px;height:32px;background:transparent;border:0;border-radius:6px;color:var(--color-text-light);flex-shrink:0}.toast-close:hover{background:#f2f2f2}
</style>
