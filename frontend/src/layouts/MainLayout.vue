<script setup lang="ts">
import { RouterView } from 'vue-router'
import Sidebar from './Sidebar.vue'
import Topbar from './Topbar.vue'
</script>

<template>
  <div class="app-shell" dir="rtl">
    <Sidebar />

    <main class="main-content">
      <Topbar />

      <div class="page-content">
        <RouterView />
      </div>
    </main>
  </div>
</template>
