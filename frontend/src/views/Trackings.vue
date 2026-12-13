<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, STATUSES, type Tracking } from '../api'

const list = ref<Tracking[]>([])
const filter = ref('')
const error = ref('')
const shown = computed(() => list.value.filter((t) => !filter.value || t.status === filter.value))
const count = (s: string) => list.value.filter((t) => t.status === s).length

async function run(task?: () => Promise<unknown>) {
  error.value = ''
  try {
    await task?.()
    list.value = await api<Tracking[]>('/me/trackings')
  } catch (e) { error.value = (e as Error).message }
}
const change = (t: Tracking) => run(() => api(`/me/trackings/${t.offer_id}`, 'PUT', { status: t.status }))
const remove = (t: Tracking) => run(() => api(`/me/trackings/${t.offer_id}`, 'DELETE'))
onMounted(() => run())
</script>

<template>
  <h1>{{ $t('trackings') }}</h1>
  <p v-if="error" role="alert">{{ $t(`errors.${$te(`errors.${error}`) ? error : 'UNKNOWN'}`) }}</p>
  <div class="row"><button @click="filter = ''">{{ $t('all') }} ({{ list.length }})</button>
    <button v-for="s in STATUSES" :key="s" :aria-pressed="filter === s" @click="filter = s">{{ $t(`status.${s}`) }} ({{ count(s) }})</button></div>
  <p v-if="!list.length && !error">{{ $t('none') }}</p>
  <article v-for="t in shown" :key="t.offer_id">
    <h2>{{ t.offer.title ?? $t('missing') }}</h2>
    <p>{{ t.offer.company_name }} <strong v-if="t.offer.status === 'expired'">{{ $t('expired') }}</strong></p>
    <p v-if="t.notes">{{ t.notes }}</p>
    <div class="row"><select v-model="t.status" @change="change(t)"><option v-for="s in STATUSES" :key="s" :value="s">{{ $t(`status.${s}`) }}</option></select>
      <RouterLink v-if="t.offer.status !== 'expired'" class="button" :to="`/offres/${t.offer.id}`">{{ $t('detail') }}</RouterLink>
      <button @click="remove(t)">{{ $t('remove') }}</button></div>
  </article>
</template>
