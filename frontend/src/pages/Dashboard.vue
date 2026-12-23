<script setup lang="ts">
import { RouterLink } from 'vue-router'

const statistics = [
  {
    label: 'إجمالي المبيعات',
    value: '—',
    note: 'بيانات المبيعات',
    icon: '↗',
  },
  {
    label: 'إيصالات المشتريات',
    value: '—',
    note: 'إجمالي الإيصالات',
    icon: '▤',
  },
  {
    label: 'الأصناف في المخزون',
    value: '—',
    note: 'عدد الأصناف',
    icon: '▦',
  },
  {
    label: 'قيمة المخزون',
    value: '—',
    note: 'القيمة الحالية',
    icon: '◈',
  },
]
</script>

<template>
  <div class="dashboard">
    <section class="dashboard-welcome">
      <div>
        <div class="welcome-label">IWAN NEXT · نظام إدارة الأعمال</div>
        <h1>مرحبًا بك في Iwan Next</h1>
        <p>كل أعمالك ومخزونك في مكان واحد. تابع عملياتك اليومية بسهولة.</p>
      </div>

      <div class="welcome-decoration"></div>
    </section>

    <section>
      <div class="section-heading">
        <div>
          <h2>نظرة عامة</h2>
          <p>ملخص مؤشرات الأعمال</p>
        </div>
      </div>

      <div class="stats-grid">
        <article
          v-for="stat in statistics"
          :key="stat.label"
          class="stat-card"
        >
          <div class="stat-card-top">
            <span class="stat-label">{{ stat.label }}</span>
            <div class="stat-icon">{{ stat.icon }}</div>
          </div>

          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-note">{{ stat.note }}</div>
        </article>
      </div>
    </section>

    <section>
      <div class="section-heading">
        <div>
          <h2>الوصول السريع</h2>
          <p>انتقل مباشرة إلى العمليات الأساسية</p>
        </div>
      </div>

      <div class="quick-actions">
        <RouterLink to="/purchases" class="quick-action">
          <div class="quick-action-icon">＋</div>
          <div>
            <h3>تسجيل مشتريات جديدة</h3>
            <p>إضافة البضاعة الواردة إلى المخزون</p>
          </div>
        </RouterLink>

        <RouterLink to="/inventory" class="quick-action">
          <div class="quick-action-icon">▦</div>
          <div>
            <h3>عرض المخزون</h3>
            <p>متابعة الأصناف والكميات</p>
          </div>
        </RouterLink>

        <RouterLink to="/reports" class="quick-action">
          <div class="quick-action-icon">▥</div>
          <div>
            <h3>التقارير</h3>
            <p>متابعة وتحليل أداء الأعمال</p>
          </div>
        </RouterLink>
      </div>
    </section>
  </div>
</template>
