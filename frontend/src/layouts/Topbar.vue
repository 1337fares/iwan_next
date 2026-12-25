<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import {
  ChevronDown,
  LogOut,
} from '@lucide/vue'

import { useSession } from '../composables/useSession'
import { useLogout } from '../composables/useLogout'
import LanguageSwitcher from '../components/LanguageSwitcher.vue'
import { __ } from '../utils/translation'

const route = useRoute()

const pageTitle = computed(() =>
  __(String(route.meta.title || 'Dashboard')),
)

const { session, loading, error } = useSession()
const { logout: logoutResource, submitLogout } = useLogout()

const userInitial = computed(() => {
  const name = session.value?.full_name || session.value?.user || ''
  return name.trim().charAt(0).toUpperCase() || '?'
})

const userMenuRef = ref<HTMLElement | null>(null)
const isMenuOpen = ref(false)
const logoutError = ref('')

const isLoggingOut = computed(() => logoutResource.loading)

function toggleUserMenu() {
  isMenuOpen.value = !isMenuOpen.value
  logoutError.value = ''
}

function closeUserMenu() {
  isMenuOpen.value = false
}

function handleDocumentClick(event: MouseEvent) {
  const target = event.target

  if (
    target instanceof Node &&
    userMenuRef.value &&
    !userMenuRef.value.contains(target)
  ) {
    closeUserMenu()
  }
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape') {
    closeUserMenu()
  }
}

async function handleLogout() {
  if (isLoggingOut.value) return

  logoutError.value = ''

  try {
    await submitLogout()
  } catch (err) {
    console.error('Logout failed:', err)

    logoutError.value =
      err instanceof Error
        ? err.message
        : __('An error occurred while logging out')
  }
}

onMounted(() => {
  document.addEventListener('click', handleDocumentClick)
  document.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleDocumentClick)
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <header class="topbar">
    <div class="page-heading">
      <div class="breadcrumb">
        <RouterLink to="/" class="breadcrumb-home">Iwan Next</RouterLink>
        <span>/</span>
        {{ pageTitle }}
      </div>

      <h2>{{ pageTitle }}</h2>
    </div>

    <div class="topbar-account">
      <LanguageSwitcher />

      <div v-if="session?.company" class="company-info">
        <span class="company-label">{{ __('Current Company') }}</span>
        <span class="company-name">{{ session.company }}</span>
      </div>

      <div class="account-divider"></div>

      <div ref="userMenuRef" class="user-menu-wrapper">
        <button
          type="button"
          class="user-menu-trigger"
          :aria-expanded="isMenuOpen"
          aria-haspopup="true"
          :aria-label="__('User account menu')"
          @click.stop="toggleUserMenu"
        >
          <div class="user-details">
            <span class="user-name">
              {{
                loading
                  ? __('Loading...')
                  : session?.full_name || __('User')
              }}
            </span>

            <span class="user-email">
              {{ session?.email || (error ? __('Unable to load account') : '') }}
            </span>
          </div>

          <img
            v-if="session?.user_image"
            :src="session.user_image"
            :alt="session.full_name"
            class="user-avatar"
          />

          <div v-else class="user-avatar user-avatar-fallback">
            {{ userInitial }}
          </div>

          <ChevronDown
            class="menu-chevron"
            :class="{ 'menu-chevron-open': isMenuOpen }"
            :stroke-width="1.8"
            aria-hidden="true"
          />
        </button>

        <Transition name="dropdown">
          <div v-if="isMenuOpen" class="user-dropdown">
            <div class="dropdown-user">
              <div class="dropdown-avatar">
                {{ userInitial }}
              </div>

              <div class="dropdown-user-details">
                <span class="dropdown-user-name">
                  {{ session?.full_name || session?.user || __('User') }}
                </span>

                <span class="dropdown-user-email">
                  {{ session?.email || '' }}
                </span>
              </div>
            </div>

            <div class="dropdown-divider"></div>

            <button
              type="button"
              class="dropdown-item logout-item"
              :disabled="isLoggingOut"
              @click="handleLogout"
            >
              <LogOut
                class="dropdown-icon"
                :stroke-width="1.8"
                aria-hidden="true"
              />

              <span>
                {{
                  isLoggingOut
                    ? __('Logging out...')
                    : __('Log out')
                }}
              </span>
            </button>

            <p v-if="logoutError" class="logout-error">
              {{ logoutError }}
            </p>
          </div>
        </Transition>
      </div>
    </div>
  </header>
</template>

<style scoped>
.topbar {
  min-height: 88px;
  padding: 16px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  background: #ffffff;
  border-bottom: 1px solid #eae8e2;
}

.page-heading {
  min-width: 0;
}

.breadcrumb {
  color: #8a9293;
  font-size: 13px;
  margin-bottom: 5px;
}

.breadcrumb-home {
  color: #4D7C82;
  text-decoration: none;
  font-weight: 600;
  transition: color 0.2s ease;
}

.breadcrumb-home:hover {
  color: #153D44;
  text-decoration: underline;
}

.breadcrumb span {
  margin: 0 7px;
  color: #c3c7c4;
}

.page-heading h2 {
  margin: 0;
  color: #153d44;
  font-size: 23px;
  font-weight: 700;
}

.topbar-account {
  display: flex;
  align-items: center;
  gap: 20px;
}

.company-info {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
}

.company-label,
.user-email {
  color: #899193;
  font-size: 12px;
}

.company-name,
.user-name {
  color: #2b3033;
  font-size: 14px;
  font-weight: 600;
}

.account-divider {
  height: 38px;
  width: 1px;
  background: #eae8e2;
}

.user-menu-wrapper {
  position: relative;
}

.user-menu-trigger {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 6px 8px;
  border: 1px solid transparent;
  border-radius: 12px;
  background: transparent;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.user-menu-trigger:hover,
.user-menu-trigger[aria-expanded='true'] {
  background: #f7f8f6;
  border-color: #eae8e2;
}

.user-details {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.user-avatar {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  object-fit: cover;
  flex-shrink: 0;
}

.user-avatar-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #153d44;
  color: #ffffff;
  font-size: 18px;
  font-weight: 700;
}

.menu-chevron {
  width: 17px;
  height: 17px;
  color: #899193;
  transition: transform 0.2s ease;
}

.menu-chevron-open {
  transform: rotate(180deg);
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 12px);
  left: 0;
  z-index: 100;
  width: 270px;
  padding: 12px;
  background: #ffffff;
  border: 1px solid #eae8e2;
  border-radius: 14px;
  box-shadow: 0 12px 35px rgba(21, 61, 68, 0.12);
}

.dropdown-user {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 6px 12px;
}

.dropdown-avatar {
  width: 42px;
  height: 42px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 50%;
  background: #153d44;
  color: #ffffff;
  font-size: 17px;
  font-weight: 700;
}

.dropdown-user-details {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.dropdown-user-name {
  color: #2b3033;
  font-size: 13px;
  font-weight: 700;
}

.dropdown-user-email {
  color: #899193;
  font-size: 11px;
  overflow-wrap: anywhere;
}

.dropdown-divider {
  height: 1px;
  margin: 4px 0 8px;
  background: #eae8e2;
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 10px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: #2b3033;
  font-family: inherit;
  font-size: 13px;
  text-align: right;
  cursor: pointer;
  transition: background 0.2s ease;
}

.dropdown-item:hover:not(:disabled) {
  background: #f7f8f6;
}

.dropdown-item:disabled {
  opacity: 0.6;
  cursor: wait;
}

.dropdown-icon {
  width: 19px;
  height: 19px;
  color: #899193;
  flex-shrink: 0;
}

.logout-item:hover:not(:disabled) {
  color: #b42318;
  background: #fff4f2;
}

.logout-item:hover:not(:disabled) .dropdown-icon {
  color: #b42318;
}

.logout-error {
  margin: 8px 4px 2px;
  color: #b42318;
  font-size: 11px;
  line-height: 1.6;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@media (max-width: 700px) {
  .topbar {
    padding: 14px 16px;
    gap: 12px;
  }

  .topbar-account {
    gap: 10px;
  }

  .company-info,
  .account-divider {
    display: none;
  }

  .page-heading h2 {
    font-size: 19px;
  }

  .user-email {
    display: none;
  }

  .user-menu-trigger {
    gap: 6px;
  }

  .user-avatar {
    width: 36px;
    height: 36px;
  }

  .user-dropdown {
    left: 0;
    width: 250px;
  }
}
</style>
