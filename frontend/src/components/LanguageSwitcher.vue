<script setup lang="ts">
import {
  currentLocale,
  allowedLocales,
  localeLoading,
  localeError,
  changeLocale,
} from '../composables/useLocale'

async function handleChange(event: Event) {
  const target = event.target as HTMLSelectElement
  const locale = target.value

  try {
    await changeLocale(locale)
  } catch {
    // The composable exposes the error through localeError.
  }
}
</script>

<template>
  <div class="language-switcher">
    <label class="sr-only" for="iwan-language">
      Language
    </label>

    <select
      id="iwan-language"
      :value="currentLocale"
      :disabled="localeLoading"
      aria-label="Select language"
      @change="handleChange"
    >
      <option
        v-for="locale in allowedLocales"
        :key="locale.code"
        :value="locale.code"
      >
        {{ locale.name }}
      </option>
    </select>

    <span
      v-if="localeError"
      class="language-error"
      role="alert"
    >
      {{ localeError }}
    </span>
  </div>
</template>

<style scoped>
.language-switcher {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.language-switcher select {
  min-width: 112px;
  height: 36px;
  padding: 0 30px 0 10px;
  border: 1px solid #dce3e3;
  border-radius: 8px;
  background-color: #ffffff;
  color: #2b3033;
  font: inherit;
  font-size: 13px;
  cursor: pointer;
  outline: none;
}

.language-switcher select:focus {
  border-color: #4d7c82;
  box-shadow: 0 0 0 2px rgb(77 124 130 / 12%);
}

.language-switcher select:disabled {
  opacity: 0.6;
  cursor: wait;
}

.language-error {
  color: #b42318;
  font-size: 12px;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
</style>
