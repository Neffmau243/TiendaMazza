<!-- components/common/BaseTable.vue -->
<template>
  <div class="base-table" tabindex="0" role="region" :aria-label="label" :aria-busy="loading">
    <table class="table data-table">
      <caption class="sr-only">{{ label }}</caption>
      <thead>
        <tr>
          <th scope="col" v-for="column in columns" :key="column.key" :class="column.align">
            {{ column.label }}
          </th>
          <th scope="col" v-if="$slots.actions">Acciones</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="text-center">
            <LoadingSpinner size="small" />
          </td>
        </tr>
        <tr v-else-if="data.length === 0">
          <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="table-empty">
            {{ emptyText }}
          </td>
        </tr>
        <tr v-else v-for="(row, index) in data" :key="row.id ?? index" @click="$emit('row-click', row)">
          <td v-for="column in columns" :key="column.key" :class="[column.align, {'cell-primary':column.key === (columns.find(c=>c.key==='nombre')?.key || columns[0]?.key)}]" :data-label="column.label">
            <slot :name="`cell-${column.key}`" :row="row" :value="row[column.key]">
              {{ row[column.key] }}
            </slot>
          </td>
          <td v-if="$slots.actions" class="actions-cell">
            <slot name="actions" :row="row" />
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import LoadingSpinner from './LoadingSpinner.vue'

defineProps({
  label: { type: String, default: "Lista de registros" },
  columns: {
    type: Array,
    required: true
  },
  data: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  emptyText: {
    type: String,
    default: 'No hay datos disponibles'
  }
})

defineEmits(['row-click'])
</script>
