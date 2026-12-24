declare global {
  interface Window {
    csrf_token?: string
  }
}

interface CsrfResponse {
  message?: {
    csrf_token?: string
  }
}

export async function refreshCsrfToken(): Promise<string> {
  const response = await fetch(
    '/api/method/iwan_next.api.session.get_csrf_token',
    {
      method: 'GET',
      credentials: 'same-origin',
      headers: {
        Accept: 'application/json',
      },
    },
  )

  const result = (await response.json()) as CsrfResponse

  if (!response.ok || !result.message?.csrf_token) {
    throw new Error('تعذر الحصول على رمز الحماية CSRF')
  }

  window.csrf_token = result.message.csrf_token

  return result.message.csrf_token
}
