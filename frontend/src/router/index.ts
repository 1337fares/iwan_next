import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '../layouts/MainLayout.vue'

const router = createRouter({
  history: createWebHistory('/iwan-next/'),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../pages/Login.vue'),
      meta: { title: 'Login' },
    },
    {
      path: '/',
      component: MainLayout,
      children: [
        {
          path: '',
          name: 'dashboard',
          component: () => import('../pages/Dashboard.vue'),
          meta: { title: 'Dashboard' },
        },
        {
          path: 'purchases',
          name: 'purchases',
          component: () => import('../pages/Purchases.vue'),
          meta: { title: 'Purchases' },
        },
        {
          path: 'inventory',
          name: 'inventory',
          component: () => import('../pages/Inventory.vue'),
          meta: { title: 'Inventory' },
        },
        {
          path: 'sales',
          name: 'sales',
          component: () => import('../pages/Sales.vue'),
          meta: { title: 'Sales' },
        },
        {
          path: 'reports',
          name: 'reports',
          component: () => import('../pages/Reports.vue'),
          meta: { title: 'Reports' },
        },
      ],
    },
  ],
})

export default router
