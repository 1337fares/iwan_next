import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '../layouts/MainLayout.vue'

const router = createRouter({
  history: createWebHistory('/iwan-next/'),
  routes: [
    {
      path: '/',
      component: MainLayout,
      children: [
        {
          path: '',
          name: 'dashboard',
          component: () => import('../pages/Dashboard.vue'),
          meta: { title: 'الرئيسية' },
        },
        {
          path: 'purchases',
          name: 'purchases',
          component: () => import('../pages/Purchases.vue'),
          meta: { title: 'المشتريات' },
        },
        {
          path: 'inventory',
          name: 'inventory',
          component: () => import('../pages/Inventory.vue'),
          meta: { title: 'المخزون' },
        },
        {
          path: 'sales',
          name: 'sales',
          component: () => import('../pages/Sales.vue'),
          meta: { title: 'المبيعات' },
        },
        {
          path: 'reports',
          name: 'reports',
          component: () => import('../pages/Reports.vue'),
          meta: { title: 'التقارير' },
        },
      ],
    },
  ],
})

export default router
