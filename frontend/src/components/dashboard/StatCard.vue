<script setup lang="ts">
import type { Component } from 'vue'

withDefaults(defineProps<{
  label: string
  value: string | number
  icon: Component
  tone?: 'teal' | 'sand' | 'sage' | 'blue'
  trend?: string
  trendDirection?: 'up' | 'down' | 'neutral'
}>(), {
  tone: 'teal',
  trend: '',
  trendDirection: 'up',
})
</script>

<template>
  <article class="stat-card" :class="`stat-${tone}`">
    <div class="stat-main">
      <div class="stat-information">
        <span class="stat-label">{{ label }}</span>
        <strong class="stat-value">{{ value }}</strong>

        <span
          v-if="trend"
          class="stat-trend"
          :class="`trend-${trendDirection}`"
        >
          <span class="trend-arrow">
            {{ trendDirection === 'down' ? '↓' : trendDirection === 'up' ? '↑' : '•' }}
          </span>
          {{ trend }}
        </span>
      </div>

      <div class="stat-icon-wrap">
        <component :is="icon" class="stat-icon" aria-hidden="true" />
      </div>
    </div>
  </article>
</template>

<style scoped>
.stat-card {
  min-width: 0;
  min-height: 158px;
  display: flex;
  align-items: center;
  padding: 20px;
  overflow: hidden;
  border: 1px solid var(--iwan-border);
  border-radius: 14px;
  background: #FFFFFF;
  box-shadow: 0 2px 8px rgba(43, 48, 51, .025);
  transition: transform .2s ease, box-shadow .2s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 9px 22px rgba(21, 61, 68, .07);
}

.stat-main {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.stat-information {
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.stat-label {
  color: var(--iwan-text);
  font-size: 14px;
  font-weight: 600;
}

.stat-value {
  color: #102E37;
  font-size: clamp(22px, 2.1vw, 29px);
  font-weight: 700;
  line-height: 1.35;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.stat-trend {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  white-space: nowrap;
}

.trend-arrow {
  font-size: 16px;
  line-height: 1;
}

.trend-up {
  background: #D8F0DF;
  color: #16834B;
}

.trend-down {
  background: #FBE3E0;
  color: #C3443C;
}

.trend-neutral {
  background: #E4EFF1;
  color: #315F61;
}

.stat-icon-wrap {
  width: 58px;
  height: 58px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 16px;
}

.stat-icon {
  width: 34px;
  height: 34px;
  stroke-width: 1.7;
}

.stat-teal {
  background: linear-gradient(135deg, #F4F8F7, #EAF1F0);
}

.stat-teal .stat-icon-wrap {
  background: #DCEBE8;
  color: #236A72;
}

.stat-sand {
  background: linear-gradient(135deg, #FCF8F0, #F8EFDF);
}

.stat-sand .stat-icon-wrap {
  background: #F0E3CA;
  color: #A17D43;
}

.stat-sage {
  background: linear-gradient(135deg, #F5F8F5, #EAF1EB);
}

.stat-sage .stat-icon-wrap {
  background: #DDEBE0;
  color: #54866D;
}

.stat-blue {
  background: linear-gradient(135deg, #F4F7F9, #EAF0F3);
}

.stat-blue .stat-icon-wrap {
  background: #DCE9EF;
  color: #58869A;
}

@media (max-width: 760px) {
  .stat-card {
    min-height: 135px;
    padding: 15px;
  }

  .stat-icon-wrap {
    width: 46px;
    height: 46px;
    border-radius: 13px;
  }

  .stat-icon {
    width: 27px;
    height: 27px;
  }

  .stat-label {
    font-size: 12px;
  }
}
</style>
