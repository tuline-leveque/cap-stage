<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, STATUSES, type Offer, type Tracking } from '../api'

const id = String(useRoute().params.id)
const offer = ref<Offer>()
const status = ref('')
const notes = ref('')
const error = ref('')

async function run(task: () => Promise<void>) {
  error.value = ''
  try { await task() } catch (e) { error.value = (e as Error).message }
}
const save = (next = status.value || 'saved') => run(async () => {
  await api(`/me/trackings/${id}`, 'PUT', { status: next, notes: notes.value })
  status.value = next
})
const remove = () => run(async () => {
  await api(`/me/trackings/${id}`, 'DELETE')
  status.value = notes.value = ''
})
onMounted(() => run(async () => {
  offer.value = await api<Offer>(`/offers/${id}`)
  const mine = (await api<Tracking[]>('/me/trackings')).find((t) => t.offer.id === offer.value?.id)
  status.value = mine?.status ?? ''
  notes.value = mine?.notes ?? ''
}))
</script>

<template>
  <p v-if="error" role="alert">{{ $t(`errors.${$te(`errors.${error}`) ? error : 'UNKNOWN'}`) }}</p>
  <template v-if="offer">
    <h1>{{ offer.title ?? $t('missing') }}</h1>
    <p>{{ offer.company_name ?? $t('missing') }}, {{ offer.city ?? $t('missing') }}</p>
    <article class="text">{{ offer.description ?? $t('missing') }}</article>
    <aside>
      <p class="row"><a class="button" :href="offer.origin_url" target="_blank" rel="noopener">{{ $t('apply') }}</a>
        <button @click="save('applied')">{{ $t('mark') }}</button></p>
      <label>{{ $t('trackings') }}<select v-model="status" @change="save()"><option value="" disabled>-</option><option v-for="s in STATUSES" :key="s" :value="s">{{ $t(`status.${s}`) }}</option></select></label>
      <label>{{ $t('notes') }}<textarea v-model="notes" /></label>
      <div class="row"><button @click="save()">{{ $t('save') }}</button><button v-if="status" @click="remove">{{ $t('remove') }}</button></div>
    </aside>
  </template>
</template>
