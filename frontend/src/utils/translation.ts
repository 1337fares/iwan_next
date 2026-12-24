import { ref, shallowRef } from 'vue'

export type TranslationArgs = readonly (string | number)[]

interface TranslationResponse {
  message?: Record<string, string>
}

const translatedMessages = shallowRef<Record<string, string>>({})

export const translationVersion = ref(0)

export const translationsLoading = ref(false)

export const translationsError = ref<string | null>(null)

let currentLocale = 'en'

const pendingRequests = new Map<string, Promise<void>>()

export function setCurrentLocale(locale: string) {
  currentLocale = locale
}

export function getCurrentLocale() {
  return currentLocale
}

export function setTranslations(messages: Record<string, string>) {
  translatedMessages.value = messages
  translationVersion.value++
}

export function getTranslations() {
  return translatedMessages.value
}

export async function loadTranslations(locale: string): Promise<void> {
  const existingRequest = pendingRequests.get(locale)

  if (existingRequest) {
    return existingRequest
  }

  const request = (async () => {
    translationsLoading.value = true
    translationsError.value = null

    try {
      const response = await fetch(
        `/api/method/iwan_next.api.localization.get_translations?lang=${encodeURIComponent(locale)}`,
        {
          method: 'GET',
          credentials: 'same-origin',
          headers: {
            Accept: 'application/json',
          },
        },
      )

      if (!response.ok) {
        throw new Error(`Translation request failed (${response.status})`)
      }

      const result = (await response.json()) as TranslationResponse

      if (!result.message || typeof result.message !== 'object') {
        throw new Error('Invalid translation response')
      }

      if (locale === currentLocale) {
        setTranslations(result.message)
      }
    } catch (error) {
      translationsError.value =
        error instanceof Error
          ? error.message
          : 'Failed to load translations'

      throw error
    } finally {
      translationsLoading.value = false
      pendingRequests.delete(locale)
    }
  })()

  pendingRequests.set(locale, request)

  return request
}

export function __(source: string, args?: TranslationArgs, context?: string): string {
  // Reading this ref makes Vue templates react to translation changes.
  void translationVersion.value

  const key = context ? `${source}:${context}` : source

  let translated = translatedMessages.value[key] || source

  if (args?.length) {
    translated = translated.replace(
      /\{(\d+)\}/g,
      (match, index: string) => {
        const value = args[Number(index)]
        return value === undefined ? match : String(value)
      },
    )
  }

  return translated
}
