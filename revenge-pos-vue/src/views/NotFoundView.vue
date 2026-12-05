<!-- views/NotFoundView.vue -->
<template>
  <div class="not-found">
    <div class="not-found-content">
      <i class="fas fa-exclamation-triangle"></i>
      <h1>404</h1>
      <h2>Página no encontrada</h2>
      <p>La página que buscas no existe o ha sido movida.</p>
      <BaseButton @click="goHome" variant="primary" icon="fa-home">
        Volver al Inicio
      </BaseButton>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import BaseButton from '@/components/common/BaseButton.vue'

const router = useRouter()

const goHome = () => {
  router.push('/dashboard')
}
</script>

<style scoped>
.not-found{display:grid;place-items:center;min-height:60dvh}.not-found-content{text-align:center;max-width:440px;padding:32px 16px}.not-found-content>i{font-size:28px;color:var(--color-action);margin-bottom:16px}.not-found h1{font-size:56px;color:var(--color-text)}.not-found h2{font-size:22px;margin:12px 0}.not-found p{color:var(--color-text-light);margin:12px 0 24px;font-size:14px}
</style>
