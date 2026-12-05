<script setup>
defineProps({
  page: { type: Number, required: true },
  total: { type: Number, required: true },
  pageSize: { type: Number, default: 25 },
  loading: Boolean
})
defineEmits(['change'])
</script>

<template>
  <nav class="pagination" aria-label="Páginas de resultados">
    <button type="button" class="btn btn-secondary" :disabled="loading || page <= 1" @click="$emit('change', page - 1)">Anterior</button>
    <span aria-live="polite">Página {{ page }} de {{ Math.max(1, Math.ceil(total / pageSize)) }} · {{ total }} registros</span>
    <button type="button" class="btn btn-secondary" :disabled="loading || page * pageSize >= total" @click="$emit('change', page + 1)">Siguiente</button>
  </nav>
</template>

<style scoped>.pagination{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:20px;padding-top:18px;border-top:1px solid var(--color-divider)}.pagination>span{font-size:12px;color:var(--color-text-light)}.pagination .btn{font-size:12px;min-height:36px;padding:8px 12px}@media(max-width:600px){.pagination .btn{min-height:44px}.pagination>span{font-size:12px;order:-1;width:100%;text-align:center}}</style>
