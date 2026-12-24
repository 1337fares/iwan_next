<script setup lang="ts">
import { RouterLink } from 'vue-router'
import logo from '../assets/images/logo.svg'
import { __ } from '../utils/translation'

import {
  HomeIcon,
  ShoppingCartIcon,
  CubeIcon,
  BanknotesIcon,
  ChartBarIcon,
  ChevronRightIcon,
  ChevronLeftIcon,
} from '@heroicons/vue/24/outline'

defineProps<{
  collapsed: boolean
}>()

const emit = defineEmits<{
  toggle: []
}>()

const navigation = [
  { title: 'Home', icon: HomeIcon, route: '/' },
  { title: 'Purchases', icon: ShoppingCartIcon, route: '/purchases' },
  { title: 'Inventory', icon: CubeIcon, route: '/inventory' },
  { title: 'Sales', icon: BanknotesIcon, route: '/sales' },
  { title: 'Reports', icon: ChartBarIcon, route: '/reports' },
]
</script>

<template>
  <aside class="sidebar" :class="{ 'sidebar-collapsed': collapsed }">
    <div class="brand">
      <RouterLink
        to="/"
        class="brand-logo-link"
        :aria-label="__('Home page')"
      >
        <span class="brand-logo-container">
          <img :src="logo" alt="Iwan" class="brand-logo" />
        </span>
      </RouterLink>

      <button
        class="sidebar-toggle"
        type="button"
        :aria-label="collapsed ? __('Expand menu') : __('Collapse menu')"
        :title="collapsed ? __('Expand menu') : __('Collapse menu')"
        @click="emit('toggle')"
      >
        <component
          :is="collapsed ? ChevronLeftIcon : ChevronRightIcon"
          class="toggle-icon"
        />
      </button>
    </div>

    <div v-if="!collapsed" class="nav-caption">
      {{ __('Main Menu') }}
    </div>

    <nav class="navigation">
      <RouterLink
        v-for="item in navigation"
        :key="item.route"
        :to="item.route"
        class="nav-item"
        active-class="active"
        :exact-active-class="item.route === '/' ? 'active' : ''"
        :title="collapsed ? __(item.title) : undefined"
      >
        <component :is="item.icon" class="nav-icon" aria-hidden="true" />
        <span v-if="!collapsed" class="nav-label">
          {{ __(item.title) }}
        </span>
      </RouterLink>
    </nav>

    <div v-if="!collapsed" class="sidebar-bottom">
      <div class="connection">
        <span class="connection-dot"></span>
        <span>{{ __('System Connected') }}</span>
      </div>
      <div class="sidebar-version">IWAN NEXT · 1.0</div>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  min-width: 260px;
  min-height: 100vh;
  padding: 30px 20px;
  display: flex;
  flex-direction: column;
  background: #153D44;
  color: white;
  transition: width 0.25s ease, min-width 0.25s ease, padding 0.25s ease;
}

.sidebar-collapsed {
  width: 86px;
  min-width: 86px;
  padding: 30px 12px;
}

.brand {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 5px 0 38px;
}

.brand-logo-link {
  display: flex;
  justify-content: center;
  align-items: center;
  text-decoration: none;
  min-width: 0;
  flex: 1;
}

.brand-logo-container {
  width: 76px;
  height: 76px;
  display: flex;
  justify-content: center;
  align-items: center;
  border-radius: 20px;
  background: #FAF7F0;
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12);
  transition: transform 0.2s ease;
}

.brand-logo-link:hover .brand-logo-container {
  transform: translateY(-2px);
}

.brand-logo {
  width: 58px;
  height: 58px;
  object-fit: contain;
}

.sidebar-toggle {
  width: 30px;
  height: 30px;
  padding: 0;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
  color: #D5E1DF;
  cursor: pointer;
  transition: background 0.2s ease;
}

.sidebar-toggle:hover {
  background: rgba(255, 255, 255, 0.18);
  color: white;
}

.toggle-icon {
  width: 18px;
  height: 18px;
}

.sidebar-collapsed .brand {
  flex-direction: column;
  padding-bottom: 32px;
}

.sidebar-collapsed .brand-logo-container {
  width: 58px;
  height: 58px;
  border-radius: 15px;
}

.sidebar-collapsed .brand-logo {
  width: 46px;
  height: 46px;
}

.nav-caption {
  padding: 0 12px 13px;
  color: #9AB5B2;
  font-size: 12px;
}

.navigation {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.nav-item {
  min-height: 48px;
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 13px 14px;
  border-radius: 10px;
  color: #D5E1DF;
  text-decoration: none;
  font-size: 15px;
  white-space: nowrap;
  transition: background 0.2s ease, color 0.2s ease;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: white;
}

.nav-item.active {
  background: #315A60;
  color: white;
  font-weight: 600;
}

.nav-icon {
  width: 22px;
  height: 22px;
  flex-shrink: 0;
  stroke-width: 1.8;
}

.sidebar-collapsed .nav-item {
  justify-content: center;
  padding: 13px 8px;
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-bottom {
  margin-top: auto;
  padding: 20px 10px 0;
}

.connection {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #C7DAD7;
  font-size: 13px;
}

.connection-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #8FB5B0;
}

.sidebar-version {
  margin-top: 18px;
  color: #91AAA7;
  font-size: 11px;
  letter-spacing: 1px;
}

@media (max-width: 760px) {
  .sidebar,
  .sidebar-collapsed {
    width: 100%;
    min-width: 0;
    min-height: auto;
    padding: 16px;
  }

  .brand,
  .sidebar-collapsed .brand {
    flex-direction: row;
    justify-content: space-between;
    padding: 0 5px 18px;
  }

  .brand-logo-container,
  .sidebar-collapsed .brand-logo-container {
    width: 52px;
    height: 52px;
  }

  .brand-logo,
  .sidebar-collapsed .brand-logo {
    width: 42px;
    height: 42px;
  }

  .navigation {
    flex-direction: row;
    overflow-x: auto;
  }

  .nav-item,
  .sidebar-collapsed .nav-item {
    flex-shrink: 0;
    justify-content: center;
    padding: 10px;
  }

  .sidebar-collapsed .brand-logo-link {
    flex: 0;
  }
}
</style>
