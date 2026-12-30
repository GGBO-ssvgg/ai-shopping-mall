<template>
  <div class="app-shell">
    <AppHeader />
    <main>
      <router-view />
    </main>
    <AppFooter />
    <AIDrawer />
    <Toast />
  </div>
</template>

<script setup>
import AppHeader from './components/layout/AppHeader.vue'
import AppFooter from './components/layout/AppFooter.vue'
import AIDrawer from './components/common/AIDrawer.vue'
import Toast from './components/common/Toast.vue'
</script>
