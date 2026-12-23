<script setup lang="ts">
import { RouterLink } from 'vue-router'

const navigation = [
  { title: 'الرئيسية', icon: '⌂', route: '/' },
  { title: 'المشتريات', icon: '▤', route: '/purchases' },
  { title: 'المخزون', icon: '▦', route: '/inventory' },
  { title: 'المبيعات', icon: '↗', route: '/sales' },
  { title: 'التقارير', icon: '▥', route: '/reports' },
]
</script>

<template>
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-mark">I</div>
      <div class="brand-text">
        <h1>Iwan <span>Next</span></h1>
        <p>إدارة الأعمال والمخزون</p>
      </div>
    </div>

    <div class="nav-caption">القائمة الرئيسية</div>

    <nav class="navigation">
      <RouterLink
        v-for="item in navigation"
        :key="item.route"
        :to="item.route"
        class="nav-item"
        active-class="active"
        :exact-active-class="item.route === '/' ? 'active' : ''"
      >
        <span class="nav-icon">{{ item.icon }}</span>
        <span>{{ item.title }}</span>
      </RouterLink>
    </nav>

    <div class="sidebar-bottom">
      <div class="connection">
        <span class="connection-dot"></span>
        <span>النظام متصل</span>
      </div>
      <div class="sidebar-version">IWAN NEXT · 1.0</div>
    </div>
  </aside>
</template>
