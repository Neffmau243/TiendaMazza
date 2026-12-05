<script setup>
defineProps({ light: Boolean, compact: Boolean })
</script>

<template>
  <span class="brand" :class="{ 'brand-light': light }" aria-label="TiendaMazza">
    <svg viewBox="0 0 40 44" aria-hidden="true"><path d="M13 15V10a7 7 0 0 1 14 0v5" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/><path class="brand-bag" d="M7 13h26l3 27H4l3-27Z" fill="currentColor"/><path class="brand-letter" d="M11 32V21h4l5 7 5-7h4v11h-4v-5l-5 7-5-7v5h-4Z"/></svg>
    <span v-if="!compact" class="brand-name">Tienda<span>Mazza</span><small>Punto de venta</small></span>
  </span>
</template>

<style scoped>
.brand { display:inline-flex;align-items:center;gap:10px;color:var(--color-text);text-decoration:none }
.brand svg { width:34px;height:38px;color:var(--color-primary);flex-shrink:0 }
.brand-letter{fill:var(--color-secondary)}
.brand-light .brand-letter{fill:var(--color-action)}
.brand-name { font-size:18px;font-weight:500;letter-spacing:-.5px;line-height:1.2 }
.brand-name>span { font-weight:600 }.brand-name small { display:block;font-size:12px;font-weight:400;letter-spacing:.4px;color:var(--color-text-light);margin-top:4px }
.brand-light { color:#ffffff }.brand-light svg { color:#fff200 }.brand-light small { color:#ffe4e4 }
</style>
