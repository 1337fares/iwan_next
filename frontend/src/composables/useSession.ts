import { ref, onMounted } from 'vue'

export interface SessionInfo {
  user: string
  full_name: string
  email: string
  user_image: string | null
  company: string | null
}

export function useSession() {
  const session = ref<SessionInfo | null>(null)
  const loading = ref(true)
  const error = ref<string | null>(null)

  async function fetchSession() {
    loading.value = true
    error.value = null

    try {
      const response = await fetch(
        '/api/method/iwan_next.api.session.get_session_info',
        {
          credentials: 'same-origin',
          headers: {
            Accept: 'application/json',
          },
        },
      )

      if (!response.ok) {
        throw new Error('تعذر تحميل بيانات المستخدم')
      }

      const result = await response.json()
      session.value = result.message
    } catch (err) {
      error.value =
        err instanceof Error ? err.message : 'حدث خطأ غير متوقع'
    } finally {
      loading.value = false
    }
  }

  onMounted(fetchSession)

  return {
    session,
    loading,
    error,
    refreshSession: fetchSession,
  }
}
