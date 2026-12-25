<script setup lang="ts">
import { ref } from 'vue'
import { RouterView } from 'vue-router'
import { isRTL } from '../composables/useLocale'
import Sidebar from './Sidebar.vue'
import Topbar from './Topbar.vue'

const sidebarCollapsed = ref(false)

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}
</script>

<template>
  <div
    class="app-shell"
    :class="{ 'sidebar-is-collapsed': sidebarCollapsed }"
    :dir="isRTL ? 'ltr' : 'rtl'"
  >
    <Sidebar
      :collapsed="sidebarCollapsed"
      :dir="isRTL ? 'rtl' : 'ltr'"
      @toggle="toggleSidebar"
    />

    <main
      class="main-content"
      :dir="isRTL ? 'rtl' : 'ltr'"
    >
      <Topbar />

      <div class="page-content">
        <RouterView />
      </div>
    </main>
  </div>
</template>

<style scoped>
.sidebar,
.main-content {
  transition: width 0.25s ease, min-width 0.25s ease;
}
</style>
