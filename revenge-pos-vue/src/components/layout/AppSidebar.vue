<script setup>
import { useNavigation } from '@/composables/useNavigation'
import { useAuth } from '@/composables/useAuth'
import BrandMark from './BrandMark.vue'
const groups=useNavigation()
const auth=useAuth()
</script>

<template>
  <aside class="sidebar" aria-label="Navegación principal">
    <router-link to="/dashboard" class="sidebar-brand"><BrandMark light /></router-link>
    <div class="store-label"><span class="store-symbol"><i class="fas fa-store" aria-hidden="true"></i></span><div>Tienda principal<small>Lima, Perú</small></div><i class="fas fa-check" aria-hidden="true"></i></div>
    <nav class="sidebar-nav">
      <div v-for="group in groups" :key="group.label" class="nav-group">
        <p class="nav-label">{{ group.label }}</p>
        <router-link v-for="item in group.items" :key="item.path" :to="item.path" class="nav-item" active-class="active">
          <i :class="['fas',item.icon]" aria-hidden="true"></i><span>{{ item.label }}</span><span v-if="item.path==='/punto-venta'" class="nav-shortcut">Caja</span>
        </router-link>
      </div>
    </nav>
    <div class="sidebar-footer"><span class="local-label"><span></span>Espacio de trabajo local</span><button class="btn-logout" @click="auth.logout"><i class="fas fa-arrow-right-from-bracket" aria-hidden="true"></i>Cerrar sesión</button></div>
  </aside>
</template>

<style scoped>
.sidebar{background:#d90000;color:#ffffff;min-width:0;display:flex;flex-direction:column;padding:26px 14px 18px;position:sticky;top:0;align-self:start;min-height:100dvh}
.sidebar-brand{display:block;padding:0 9px;margin-bottom:30px}.store-label{display:flex;align-items:center;gap:10px;padding:12px 9px;border:1px solid #ffffff55;border-radius:8px;font-size:12px;margin:0 4px 26px;color:#ffffff}.store-label>i{margin-left:auto;font-size:12px;color:#fff200}.store-label small{display:block;color:#ffe4e4;font-size:12px}.store-symbol{font-size:16px;color:#ffffff}
.sidebar-nav{flex:1}.nav-group+.nav-group{margin-top:25px}.nav-label{font-size:12px;font-weight:500;color:#ffe4e4;padding:0 12px;margin-bottom:8px;letter-spacing:.2px}.nav-item{display:flex;align-items:center;gap:12px;border-radius:7px;padding:11px 12px;font-size:12px;min-height:42px;margin:2px 0;color:#ffffff;transition:color 160ms,background-color 160ms}.nav-item>i{width:17px;font-size:14px;opacity:.85}.nav-item:hover{background:#b80000;color:#fff}.nav-item.active{background:#fff;color:var(--color-action)}.nav-item.active>i{color:var(--color-action)}.nav-shortcut{font-size:12px;padding:1px 5px;border:1px solid #ffffff88;border-radius:4px;margin-left:auto;color:#ffffff}
.sidebar-footer{margin-top:36px;padding:18px 8px 0;border-top:1px solid #ffffff55}.local-label{display:flex;align-items:center;gap:7px;font-size:12px;color:#ffe4e4;margin-bottom:14px}.local-label>span{width:5px;height:5px;border-radius:50%;background:#fff200}.btn-logout{border:0;background:transparent;color:#ffffff;display:flex;gap:12px;align-items:center;font-size:12px;min-height:40px;width:100%;border-radius:6px}.btn-logout:hover{color:#fff}
@media(max-width:1023px){.sidebar{display:none}}
.nav-item.active .nav-shortcut{border-color:#e7baba;color:var(--color-action)}
</style>
