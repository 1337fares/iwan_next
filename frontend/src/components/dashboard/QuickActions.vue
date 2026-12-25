<script setup lang="ts">
import { RouterLink } from 'vue-router'
import {
  Plus,
  Package,
  ChartColumn,
  ArrowUpLeft,
  ArrowUpRight,
} from '@lucide/vue'

import { __ } from '../../utils/translation'

const quickActions = [
  {
    title: 'Create New Purchase',
    description: 'Add incoming goods to inventory',
    route: '/purchases',
    icon: Plus,
    tone: 'purchase',
  },
  {
    title: 'View Inventory',
    description: 'Track items and quantities',
    route: '/inventory',
    icon: Package,
    tone: 'inventory',
  },
  {
    title: 'Reports',
    description: 'Monitor and analyze business performance',
    route: '/reports',
    icon: ChartColumn,
    tone: 'reports',
  },
]

const isRTL = () => document.documentElement.dir === 'rtl'
</script>

<template>
  <section class="quick-actions-section">
    <div class="section-heading">
      <div>
        <h2>{{ __('Quick Actions') }}</h2>
        <p>{{ __('Go directly to essential operations') }}</p>
      </div>
    </div>

    <div class="quick-actions-grid">
      <RouterLink
        v-for="action in quickActions"
        :key="action.route"
        :to="action.route"
        class="quick-action"
        :class="`quick-${action.tone}`"
      >
        <div class="quick-action-icon">
          <component :is="action.icon" aria-hidden="true" />
        </div>

        <div class="quick-action-content">
          <h3>{{ __(action.title) }}</h3>
          <p>{{ __(action.description) }}</p>
        </div>

        <div class="quick-action-arrow" aria-hidden="true">
          <component :is="isRTL() ? ArrowUpLeft : ArrowUpRight" />
        </div>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
.quick-actions-section {
  width: 100%;
}

.section-heading {
  margin-bottom: 16px;
}

.section-heading h2 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 19px;
  font-weight: 700;
}

.section-heading p {
  margin: 5px 0 0;
  color: #89918F;
  font-size: 13px;
}

.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.quick-action {
  min-width: 0;
  min-height: 100px;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px;
  border: 1px solid var(--iwan-border);
  border-radius: 14px;
  background: #FFFFFF;
  text-decoration: none;
  box-shadow: 0 2px 8px rgba(43, 48, 51, .025);
  transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}

.quick-action:hover {
  transform: translateY(-3px);
  border-color: #B9CECA;
  box-shadow: 0 9px 22px rgba(21, 61, 68, .07);
}

.quick-action:focus-visible {
  outline: 3px solid rgba(77, 124, 130, .35);
  outline-offset: 3px;
}

.quick-action-icon {
  width: 46px;
  height: 46px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 13px;
}

.quick-action-icon :deep(svg) {
  width: 23px;
  height: 23px;
  stroke-width: 1.8;
}

.quick-purchase .quick-action-icon {
  background: #F4EFE5;
  color: #9A7B4E;
}

.quick-inventory .quick-action-icon {
  background: #E8F0EE;
  color: #315F61;
}

.quick-reports .quick-action-icon {
  background: #EAF0F3;
  color: #587E91;
}

.quick-action-content {
  min-width: 0;
  flex: 1;
}

.quick-action h3 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 14px;
  font-weight: 650;
  line-height: 1.5;
}

.quick-action p {
  margin: 5px 0 0;
  color: #929A98;
  font-size: 11px;
  line-height: 1.6;
}

.quick-action-arrow {
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: #F5F7F5;
  color: #81928D;
}

.quick-action-arrow :deep(svg) {
  width: 17px;
  height: 17px;
}

@media (max-width: 900px) {
  .quick-actions-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .quick-action {
    min-height: 88px;
    padding: 14px;
  }
}
</style>
