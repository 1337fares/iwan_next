<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { CalendarDays, Clock } from '@lucide/vue'
import { __ } from '../../utils/translation'
import { currentLocale } from '../../composables/useLocale'

const dateLabel = ref('')
const timeLabel = ref('')

let clockInterval: ReturnType<typeof setInterval> | undefined

function updateDateTime() {
  const locale = currentLocale.value === 'ar' ? 'ar-EG' : 'en-GB'
  const now = new Date()

  dateLabel.value = new Intl.DateTimeFormat(locale, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(now)

  timeLabel.value = new Intl.DateTimeFormat(locale, {
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  }).format(now)
}

watch(currentLocale, updateDateTime)

onMounted(() => {
  updateDateTime()
  clockInterval = setInterval(updateDateTime, 30_000)
})

onBeforeUnmount(() => {
  if (clockInterval) clearInterval(clockInterval)
})
</script>

<template>
  <header class="dashboard-header">
    <div class="welcome-content">
      <h1>
        {{ __('Welcome to Iwan Next') }}
        <span class="welcome-wave">👋</span>
      </h1>

      <p v-if="currentLocale !== 'ar'">
        {{ __('Your business summary for today') }}
      </p>
    </div>

    <div class="header-date">
      <div class="date-item">
        <CalendarDays class="date-icon" aria-hidden="true" />
        <span>{{ dateLabel }}</span>
      </div>

      <span class="date-divider"></span>

      <div class="date-item">
        <Clock class="date-icon" aria-hidden="true" />
        <span>{{ timeLabel }}</span>
      </div>
    </div>
  </header>
</template>

<style scoped>
.dashboard-header {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 22px;
}

.welcome-content {
  min-width: 0;
  text-align: start;
}

.welcome-content h1 {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 9px;
  margin: 0;
  color: var(--iwan-primary);
  font-size: clamp(22px, 2.2vw, 29px);
  font-weight: 700;
  line-height: 1.5;
}

.welcome-wave {
  font-size: .85em;
}

.welcome-content p {
  margin: 3px 0 0;
  color: #647572;
  font-size: 14px;
}

.header-date {
  display: flex;
  align-items: center;
  gap: 13px;
  flex-shrink: 0;
  padding: 12px 16px;
  border: 1px solid var(--iwan-border);
  border-radius: 12px;
  background: rgba(255, 255, 255, .7);
  color: var(--iwan-text);
  font-size: 13px;
}

.date-item {
  display: flex;
  align-items: center;
  gap: 7px;
  white-space: nowrap;
}

.date-icon {
  width: 17px;
  height: 17px;
  color: var(--iwan-muted);
  stroke-width: 1.9;
}

.date-divider {
  width: 1px;
  height: 19px;
  background: var(--iwan-border);
}

@media (max-width: 760px) {
  .dashboard-header {
    align-items: stretch;
    flex-direction: column;
    gap: 13px;
  }

  .welcome-content h1 {
    font-size: 22px;
  }

  .header-date {
    align-self: flex-start;
    padding: 10px 12px;
    font-size: 11px;
  }

  .date-item {
    gap: 5px;
  }

  .date-icon {
    width: 15px;
    height: 15px;
  }
}
</style>
