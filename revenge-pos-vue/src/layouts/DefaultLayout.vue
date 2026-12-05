<script setup>
import AppSidebar from '@/components/layout/AppSidebar.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
</script>

<template>
  <a href="#main-content" class="skip-link">Ir al contenido</a>
  <div class="app-layout">
    <AppSidebar />
    <div class="app-main">
      <AppHeader />
      <main id="main-content" class="app-content" tabindex="-1"><slot /></main>
      <AppFooter />
    </div>
  </div>
</template>

<style scoped>
.app-layout{min-height:100dvh;display:grid;grid-template-columns:224px minmax(0,1fr)}
.app-main{min-width:0;display:flex;flex-direction:column}.app-content{width:100%;max-width:1520px;padding:32px 36px;margin-inline:auto;flex:1;outline:none}
.skip-link{position:fixed;left:16px;top:-80px;z-index:100;background:var(--color-text);color:white;padding:12px 20px;border-radius:8px}.skip-link:focus{top:12px}
@media(max-width:1200px){.app-content{padding:28px 24px}}
@media(max-width:1023px){.app-layout{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.app-content{padding:24px 16px}}
</style>
