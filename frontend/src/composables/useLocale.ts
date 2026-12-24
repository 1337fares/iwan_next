import { ref, computed } from 'vue'
import { loadTranslations, setCurrentLocale } from '../utils/translation'
import { refreshCsrfToken } from '../utils/csrf'

export interface LocaleOption {
  code: string
  name: string
}

interface ApiResponse<T> {
  message?: T
}

const SUPPORTED_LOCALES: LocaleOption[] = [
  { code: 'ar', name: 'العربية' },
  { code: 'en', name: 'English' },
  { code: 'es', name: 'Español' },
  { code: 'fr', name: 'Français' },
]

const STORAGE_KEY = 'iwan_next_language'

export const currentLocale = ref('en')
export const allowedLocales = ref<LocaleOption[]>(SUPPORTED_LOCALES)
export const localeLoading = ref(false)
export const localeError = ref<string | null>(null)

export const isRTL = computed(() => currentLocale.value === 'ar')
export const currentLocaleName = computed(
  () =>
    allowedLocales.value.find(
      (locale) => locale.code === currentLocale.value,
    )?.name ?? currentLocale.value,
)

function updateDocumentDirection(locale: string) {
  const rtl = locale === 'ar'

  document.documentElement.lang = locale
  document.documentElement.dir = rtl ? 'rtl' : 'ltr'
  document.documentElement.classList.toggle('rtl', rtl)
}

function getInitialLocale(): string {
  const bootLocale = (window as Window & { lang?: string }).lang
  const savedLocale = localStorage.getItem(STORAGE_KEY)
  const browserLocale = navigator.language.split('-')[0]

  for (const locale of [bootLocale, savedLocale, browserLocale]) {
    if (locale && SUPPORTED_LOCALES.some((item) => item.code === locale)) {
      return locale
    }
  }

  return 'en'
}

async function getApiMessage<T>(url: string): Promise<T> {
  const response = await fetch(url, {
    method: 'GET',
    credentials: 'same-origin',
    headers: { Accept: 'application/json' },
  })

  if (!response.ok) {
    throw new Error(`Request failed (${response.status})`)
  }

  const result = (await response.json()) as ApiResponse<T>

  if (result.message === undefined) {
    throw new Error('Invalid API response')
  }

  return result.message
}

function applyLocale(locale: string) {
  currentLocale.value = locale
  setCurrentLocale(locale)
  updateDocumentDirection(locale)
  localStorage.setItem(STORAGE_KEY, locale)
}

export async function initializeLocale(): Promise<void> {
  localeLoading.value = true
  localeError.value = null

  try {
    let initialLocale = getInitialLocale()

    try {
      const locales = await getApiMessage<LocaleOption[]>(
        '/api/method/iwan_next.api.localization.get_allowed_locales',
      )

      if (Array.isArray(locales) && locales.length > 0) {
        allowedLocales.value = locales
      }

      const userLanguage = await getApiMessage<{ locale: string }>(
        '/api/method/iwan_next.api.localization.get_user_language',
      )

      if (
        userLanguage.locale &&
        allowedLocales.value.some(
          (locale) => locale.code === userLanguage.locale,
        )
      ) {
        initialLocale = userLanguage.locale
      }
    } catch {
      // Guest users cannot access the authenticated localization APIs.
      // Use the boot, saved, or browser language as a fallback.
    }

    if (
      !allowedLocales.value.some(
        (locale) => locale.code === initialLocale,
      )
    ) {
      initialLocale = 'en'
    }

    applyLocale(initialLocale)

    try {
      await loadTranslations(initialLocale)
    } catch {
      // The app remains usable with source strings if translations fail.
    }
  } finally {
    localeLoading.value = false
  }
}

export async function changeLocale(locale: string): Promise<void> {
  if (
    !allowedLocales.value.some((item) => item.code === locale) ||
    locale === currentLocale.value
  ) {
    return
  }

  localeLoading.value = true
  localeError.value = null

  try {
    const csrfToken = await refreshCsrfToken()

    const response = await fetch(
      '/api/method/iwan_next.api.localization.change_user_language',
      {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-Frappe-CSRF-Token': csrfToken,
        },
        body: new URLSearchParams({ locale }),
      },
    )

    if (!response.ok) {
      throw new Error(`Language update failed (${response.status})`)
    }

    applyLocale(locale)

    try {
      await loadTranslations(locale)
    } catch {
      localeError.value = 'تعذر تحميل بعض الترجمات'
    }
  } catch (error) {
    localeError.value =
      error instanceof Error
        ? error.message
        : 'تعذر تغيير اللغة'

    throw error
  } finally {
    localeLoading.value = false
  }
}
