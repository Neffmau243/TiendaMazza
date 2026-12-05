<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import MobileMenu from './MobileMenu.vue'
const route=useRoute()
const auth=useAuthStore()
const initials=computed(()=>auth.userName.split(' ').filter(Boolean).slice(0,2).map(word=>word[0]).join('') || 'TM')
const date=new Intl.DateTimeFormat('es-PE',{day:'numeric',month:'long',timeZone:'America/Lima'}).format(new Date())
const titles={Dashboard:'Resumen',PuntoVenta:'Punto de venta',Usuarios:'Equipo'}
</script>

<template>
  <header class="app-header">
    <div class="header-location"><MobileMenu /><span class="breadcrumb-parent">Tienda principal</span><span class="breadcrumb-separator">/</span><span class="breadcrumb-current">{{ titles[route.name] || route.meta.title }}</span></div>
    <div class="header-right"><span class="header-date"><i class="far fa-calendar" aria-hidden="true"></i>{{ date }}</span><span class="header-divider"></span><div class="user-info"><span>{{ auth.userName }}</span><small>{{ auth.roleName }}</small></div><span class="user-avatar" :aria-label="auth.userName">{{ initials }}</span></div>
  </header>
</template>

<style scoped>
.app-header{height:76px;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:0 36px;border-bottom:1px solid var(--color-border);background:#fff;min-width:0}.header-location,.header-right{display:flex;align-items:center;gap:14px;min-width:0}.breadcrumb-parent{font-size:12px;color:var(--color-text-light)}.breadcrumb-separator{color:#b5bdb0}.breadcrumb-current{font-size:12px;font-weight:600;white-space:nowrap}.header-date{font-size:12px;color:var(--color-text-light);display:flex;gap:8px;align-items:center;white-space:nowrap}.header-divider{height:26px;width:1px;background:var(--color-border);margin-inline:6px}.user-info{display:flex;flex-direction:column;font-size:12px;text-align:right;line-height:1.5}.user-info>span{font-weight:600}.user-info small{font-size:12px;color:var(--color-text-light)}.user-avatar{display:grid;place-items:center;width:34px;height:34px;flex-shrink:0;border-radius:50%;background:#f2f2f2;color:#555555;font-size:12px;font-weight:600}
@media(max-width:1023px){.app-header{padding:0 24px;height:68px}.breadcrumb-parent,.breadcrumb-separator{display:none}}
@media(max-width:600px){.app-header{padding:0 16px;height:64px}.header-date,.header-divider,.user-info{display:none}.header-location{gap:10px}.breadcrumb-current{font-size:13px}}
</style>
