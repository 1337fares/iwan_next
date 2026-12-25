<script setup lang="ts">
import {
  TrendingUp,
  Receipt,
  Package,
  Wallet,
} from '@lucide/vue'

import { __ } from '../../utils/translation'
import { currentLocale } from '../../composables/useLocale'
import StatCard from './StatCard.vue'

const statistics = [
  {
    label: 'Total Sales',
    value: '—',
    icon: TrendingUp,
    tone: 'teal' as const,
  },
  {
    label: 'Purchase Receipts',
    value: '—',
    icon: Receipt,
    tone: 'sand' as const,
  },
  {
    label: 'Inventory Items',
    value: '—',
    icon: Package,
    tone: 'sage' as const,
  },
  {
    label: 'Inventory Value',
    value: '—',
    icon: Wallet,
    tone: 'blue' as const,
  },
]
</script>

<template>
  <section class="dashboard-stats">
    <div v-if="currentLocale !== 'ar'" class="stats-heading">
      <div>
        <h2>{{ __('Business Overview') }}</h2>
        <p>{{ __('Your business performance at a glance') }}</p>
      </div>
    </div>

    <div class="stats-grid">
      <StatCard
        v-for="stat in statistics"
        :key="stat.label"
        :label="__(stat.label)"
        :value="stat.value"
        :icon="stat.icon"
        :tone="stat.tone"
      />
    </div>
  </section>
</template>

<style scoped>
.dashboard-stats {
  width: 100%;
}

.stats-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.stats-heading h2 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 19px;
  font-weight: 700;
}

.stats-heading p {
  margin: 5px 0 0;
  color: #89918F;
  font-size: 13px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 1100px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 480px) {
  .stats-grid {
    gap: 10px;
  }
}
</style>
