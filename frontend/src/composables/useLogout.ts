import { ref } from 'vue'
import { refreshCsrfToken } from '../utils/csrf'

export function useLogout() {
  const loading = ref(false)

  const logout = {
    get loading() {
      return loading.value
    },
  }

  async function submitLogout() {
    if (loading.value) return

    loading.value = true

    try {
      const csrfToken = await refreshCsrfToken()

      const response = await fetch('/api/method/logout', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          Accept: 'application/json',
          'X-Frappe-CSRF-Token': csrfToken,
        },
      })

      if (!response.ok) {
        const body = await response.text()
        throw new Error(`Logout failed (${response.status}): ${body}`)
      }

      window.location.assign('/iwan-next/login')
    } finally {
      loading.value = false
    }
  }

  return {
    logout,
    submitLogout,
  }
}
