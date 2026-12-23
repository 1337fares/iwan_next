<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const pageTitle = computed(() => String(route.meta.title || 'Iwan Next'))
</script>

<template>
  <header class="topbar">
    <div class="page-heading">
      <div class="breadcrumb">Iwan Next <span>/</span> {{ pageTitle }}</div>
      <h2>{{ pageTitle }}</h2>
    </div>
  </header>
</template>
