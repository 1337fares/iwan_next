<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  if (loading.value) return

  error.value = ''
  loading.value = true

  try {
    const response = await fetch('/api/method/login', {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: new URLSearchParams({
        usr: username.value.trim(),
        pwd: password.value,
      }),
    })

    const result = await response.json()

    if (!response.ok || result.message !== 'Logged In') {
      throw new Error(
        result.message || 'اسم المستخدم أو كلمة المرور غير صحيحة',
      )
    }

    await router.replace({ name: 'dashboard' })
  } catch (err) {
    error.value =
      err instanceof Error
        ? err.message
        : 'تعذر تسجيل الدخول، حاول مرة أخرى'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page" dir="rtl">
    <section class="login-card">
      <div class="brand-mark">I</div>

      <h1>Iwan Next</h1>
      <p class="subtitle">مرحباً بعودتك</p>
      <p class="description">سجّل الدخول إلى حسابك للمتابعة</p>

      <form @submit.prevent="handleLogin">
        <label for="username">اسم المستخدم أو البريد الإلكتروني</label>
        <input
          id="username"
          v-model="username"
          type="text"
          autocomplete="username"
          placeholder="أدخل اسم المستخدم أو البريد الإلكتروني"
          required
          autofocus
        />

        <label for="password">كلمة المرور</label>
        <input
          id="password"
          v-model="password"
          type="password"
          autocomplete="current-password"
          placeholder="أدخل كلمة المرور"
          required
        />

        <p v-if="error" class="error-message">
          {{ error }}
        </p>

        <button type="submit" :disabled="loading">
          {{ loading ? 'جاري تسجيل الدخول...' : 'تسجيل الدخول' }}
        </button>
      </form>

      <p class="footer-text">Iwan Next · Business Management</p>
    </section>
  </main>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: #faf7f0;
  font-family: inherit;
}

.login-card {
  width: 100%;
  max-width: 420px;
  padding: 42px 36px;
  background: #ffffff;
  border: 1px solid #eae8e2;
  border-radius: 20px;
  box-shadow: 0 16px 50px rgba(21, 61, 68, 0.08);
}

.brand-mark {
  width: 54px;
  height: 54px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 18px;
  border-radius: 15px;
  background: #153d44;
  color: white;
  font-size: 30px;
  font-weight: 800;
}

h1 {
  margin: 0;
  color: #153d44;
  font-size: 27px;
  text-align: center;
}

.subtitle {
  margin: 12px 0 4px;
  color: #2b3033;
  font-size: 17px;
  font-weight: 700;
  text-align: center;
}

.description {
  margin: 0 0 30px;
  color: #899193;
  font-size: 13px;
  text-align: center;
}

form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

label {
  margin-top: 8px;
  color: #2b3033;
  font-size: 13px;
  font-weight: 600;
}

input {
  width: 100%;
  box-sizing: border-box;
  padding: 13px 14px;
  border: 1px solid #e1e5e2;
  border-radius: 9px;
  outline: none;
  background: #ffffff;
  color: #2b3033;
  font: inherit;
  font-size: 13px;
  text-align: right;
}

input:focus {
  border-color: #4d7c82;
  box-shadow: 0 0 0 3px rgba(77, 124, 130, 0.12);
}

button {
  margin-top: 18px;
  padding: 14px;
  border: 0;
  border-radius: 9px;
  background: #153d44;
  color: #ffffff;
  font: inherit;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s ease;
}

button:hover:not(:disabled) {
  background: #24545b;
}

button:disabled {
  opacity: 0.65;
  cursor: wait;
}

.error-message {
  margin: 8px 0 0;
  color: #b42318;
  font-size: 12px;
  line-height: 1.6;
}

.footer-text {
  margin: 28px 0 0;
  color: #a0a7a5;
  font-size: 11px;
  text-align: center;
}
</style>
