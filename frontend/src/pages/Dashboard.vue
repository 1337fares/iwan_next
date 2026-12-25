<script setup lang="ts">
import { __ } from '../utils/translation'

import DashboardHeader from '../components/dashboard/DashboardHeader.vue'
import DashboardStats from '../components/dashboard/DashboardStats.vue'
import QuickActions from '../components/dashboard/QuickActions.vue'
</script>

<template>
  <main class="dashboard">
    <DashboardHeader />

    <DashboardStats />

    <QuickActions />

    <footer class="dashboard-footer">
      <div class="footer-mark">
        <span class="footer-mark-dot"></span>
        <span>IWAN NEXT</span>
      </div>

      <span class="footer-caption">
        {{ __('Business management, made simpler.') }}
      </span>
    </footer>
  </main>
</template>

<style scoped>
.dashboard {
  width: 100%;
  max-width: 1500px;
  margin: 0 auto;
  padding-bottom: 28px;
}

.dashboard-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 42px;
  padding: 17px 2px 0;
  border-top: 1px solid var(--iwan-border);
}

.footer-mark {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #71817C;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.4px;
}

.footer-mark-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--iwan-muted);
}

.footer-caption {
  color: #A1A8A4;
  font-size: 11px;
}

@media (max-width: 760px) {
  .dashboard-footer {
    margin-top: 32px;
  }
}

@media (max-width: 380px) {
  .footer-caption {
    font-size: 10px;
  }
}
</style>
