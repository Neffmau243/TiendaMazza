<script setup>
import { ref, watch } from 'vue'
import { useNavigation } from '@/composables/useNavigation'
import { useAuth } from '@/composables/useAuth'
import BrandMark from './BrandMark.vue'
const isOpen=ref(false)
const drawer=ref(null)
const groups=useNavigation()
const auth=useAuth()
watch(isOpen,async value=>{if(value)drawer.value?.showModal();else drawer.value?.close()})
const close=()=>{isOpen.value=false}
</script>

<template>
  <div class="mobile-menu">
    <button class="menu-trigger" aria-label="Abrir navegación" :aria-expanded="isOpen" @click="isOpen=true"><i class="fas fa-bars" aria-hidden="true"></i></button>
    <Teleport to="body"><dialog ref="drawer" class="mobile-drawer" aria-label="Navegación de TiendaMazza" @cancel.prevent="close" @click="event=>{if(event.target===drawer)close()}">
      <div class="drawer-heading"><BrandMark /><button class="menu-trigger" aria-label="Cerrar navegación" @click="close"><i class="fas fa-xmark" aria-hidden="true"></i></button></div>
      <nav><div v-for="group in groups" :key="group.label" class="drawer-group"><p>{{ group.label }}</p><router-link v-for="item in group.items" :key="item.path" :to="item.path" active-class="active" @click="close"><i :class="['fas',item.icon]" aria-hidden="true"></i>{{ item.label }}</router-link></div></nav>
      <button class="drawer-logout" @click="close();auth.logout()"><i class="fas fa-arrow-right-from-bracket" aria-hidden="true"></i>Cerrar sesión</button>
    </dialog></Teleport>
  </div>
</template>

<style scoped>
.mobile-menu{display:none}.menu-trigger{display:grid;place-items:center;border:0;background:transparent;color:var(--color-text);width:44px;height:44px;border-radius:8px;font-size:17px}.menu-trigger:hover{background:#f2f2f2}.mobile-drawer{inset:0 auto 0 0;max-height:100dvh;min-height:100dvh;width:min(320px,88vw);max-width:88vw;border:0;padding:24px;background:#fff;box-shadow:var(--shadow-lg)}.mobile-drawer::backdrop{background:#18271e66}.drawer-heading{display:flex;align-items:center;justify-content:space-between;margin-bottom:30px}.drawer-group+.drawer-group{margin-top:22px}.drawer-group>p{font-size:12px;color:var(--color-text-light);margin-bottom:7px}.drawer-group>a{display:flex;gap:14px;align-items:center;min-height:44px;padding:10px 12px;border-radius:7px;font-size:13px}.drawer-group>a>i{width:16px}.drawer-group>a.active{background:var(--color-primary-soft);color:var(--color-primary);font-weight:600}.drawer-logout{display:flex;gap:14px;align-items:center;margin-top:32px;background:transparent;border:0;min-height:44px;font-size:13px;padding:10px 12px;color:var(--color-text-light)}
@media(max-width:1023px){.mobile-menu{display:block}}
</style>
