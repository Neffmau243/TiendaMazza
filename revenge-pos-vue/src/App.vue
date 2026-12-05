<!-- src/App.vue -->
<template>
  <component :is="layout">
    <router-view v-slot="{ Component }">
      <Transition name="page" :css="pointerNavigation" :appear="pointerNavigation">
        <component :is="Component" :key="route.path" />
      </Transition>
    </router-view>
  </component>
  <ToastContainer />
</template>

<script setup>
import { computed, ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import AuthLayout from '@/layouts/AuthLayout.vue'
import ToastContainer from '@/components/common/ToastContainer.vue'

const route = useRoute()
const pointerNavigation = ref(true)
const usePointerMotion = () => { pointerNavigation.value = true }
const skipKeyboardMotion = () => { pointerNavigation.value = false }
onMounted(() => {
  window.addEventListener('pointerdown', usePointerMotion, true)
  window.addEventListener('keydown', skipKeyboardMotion, true)
})
onBeforeUnmount(() => {
  window.removeEventListener('pointerdown', usePointerMotion, true)
  window.removeEventListener('keydown', skipKeyboardMotion, true)
})

const layout = computed(() => {
  const layoutName = route.meta.layout || 'default'
  return layoutName === 'auth' ? AuthLayout : DefaultLayout
})
</script>

<style>
.page-enter-active {
  transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out);
}
.page-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
/* Show the next page immediately; never queue navigation behind an exit. */
.page-leave-active { display: none; }
@media (prefers-reduced-motion: reduce) {
  .page-enter-active { transition: none !important; }
  .page-enter-from { opacity: 1; transform: none; }
}
</style>
