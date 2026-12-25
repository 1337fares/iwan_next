<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { __ } from '../utils/translation'

import {
  ArrowTrendingUpIcon,
  ReceiptPercentIcon,
  CubeIcon,
  BanknotesIcon,
  PlusIcon,
  ChartBarIcon,
} from '@heroicons/vue/24/outline'

const statistics = [
  {
    label: 'Total Sales',
    value: '—',
    note: 'Sales data',
    icon: ArrowTrendingUpIcon,
  },
  {
    label: 'Purchase Receipts',
    value: '—',
    note: 'Total receipts',
    icon: ReceiptPercentIcon,
  },
  {
    label: 'Inventory Items',
    value: '—',
    note: 'Number of items',
    icon: CubeIcon,
  },
  {
    label: 'Inventory Value',
    value: '—',
    note: 'Current value',
    icon: BanknotesIcon,
  },
]

const quickActions = [
  {
    title: 'Create New Purchase',
    description: 'Add incoming goods to inventory',
    route: '/purchases',
    icon: PlusIcon,
  },
  {
    title: 'View Inventory',
    description: 'Track items and quantities',
    route: '/inventory',
    icon: CubeIcon,
  },
  {
    title: 'Reports',
    description: 'Monitor and analyze business performance',
    route: '/reports',
    icon: ChartBarIcon,
  },
]
</script>

<template>
  <div class="dashboard">
    <section class="dashboard-welcome">
      <div>
        <div class="welcome-label">
          {{ __('IWAN NEXT · Business Management') }}
        </div>

        <h1>{{ __('Welcome to Iwan Next') }}</h1>

        <p>
          {{ __('All your business operations and inventory in one place. Manage your daily operations with ease.') }}
        </p>
      </div>

      <div class="welcome-decoration"></div>
    </section>

    <section>
      <div class="section-heading">
        <div>
          <h2>{{ __('Overview') }}</h2>
          <p>{{ __('Business metrics summary') }}</p>
        </div>
      </div>

      <div class="stats-grid">
        <article
          v-for="stat in statistics"
          :key="stat.label"
          class="stat-card"
        >
          <div class="stat-card-top">
            <span class="stat-label">{{ __(stat.label) }}</span>

            <div class="stat-icon">
              <component
                :is="stat.icon"
                class="dashboard-icon"
                aria-hidden="true"
              />
            </div>
          </div>

          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-note">{{ __(stat.note) }}</div>
        </article>
      </div>
    </section>

    <section>
      <div class="section-heading">
        <div>
          <h2>{{ __('Quick Access') }}</h2>
          <p>{{ __('Go directly to essential operations') }}</p>
        </div>
      </div>

      <div class="quick-actions">
        <RouterLink
          v-for="action in quickActions"
          :key="action.route"
          :to="action.route"
          class="quick-action"
        >
          <div class="quick-action-icon">
            <component
              :is="action.icon"
              class="dashboard-icon"
              aria-hidden="true"
            />
          </div>

          <div>
            <h3>{{ __(action.title) }}</h3>
            <p>{{ __(action.description) }}</p>
          </div>
        </RouterLink>
      </div>
    </section>
  </div>
</template>

<style scoped>
.dashboard-icon {
  width: 24px;
  height: 24px;
  stroke-width: 1.8;
  flex-shrink: 0;
}
</style>
