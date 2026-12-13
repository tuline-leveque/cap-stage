<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ErrorAlert from '../components/ErrorAlert.vue'
import { getOffer } from '../services/offerService'
import { deleteTracking, getTrackings, saveTracking } from '../services/trackingService'
import { STATUSES, type Offer, type Status } from '../utils/types'
import { useError } from '../utils/useError'

const id = String(useRoute().params.id)
const offer = ref<Offer>()
const status = ref<Status | ''>('')
const notes = ref('')
const { error, run } = useError()

const save = (next: Status = status.value || 'saved') => run(async () => {
  await saveTracking(id, next, notes.value)
  status.value = next
})
const remove = () => run(async () => {
  await deleteTracking(id)
  status.value = ''
  notes.value = ''
})
onMounted(() => run(async () => {
  offer.value = await getOffer(id)
  const mine = (await getTrackings()).find((t) => t.offer.id === offer.value?.id)
  status.value = mine?.status ?? ''
  notes.value = mine?.notes ?? ''
}))
</script>

<template>
  <RouterLink to="/" class="btn btn-link px-0">{{ $t('back') }}</RouterLink>
  <ErrorAlert :code="error" />
  <div v-if="offer" class="row g-4">
    <div class="col-lg-8">
      <h1 class="h2">{{ offer.title ?? $t('missing') }}</h1>
      <p class="text-body-secondary">{{ offer.company_name ?? $t('missing') }}, {{ offer.city ?? $t('missing') }}</p>
      <div class="card card-body description">{{ offer.description ?? $t('missing') }}</div>
    </div>
    <aside class="col-lg-4">
      <div class="card card-body application">
        <h2 class="h5">{{ $t('application') }}</h2>
        <a class="btn btn-primary mb-2" :href="offer.origin_url" target="_blank" rel="noopener">{{ $t('apply') }}</a>
        <button type="button" class="btn btn-outline-success mb-3" @click="save('applied')">{{ $t('mark') }}</button>
        <label class="form-label">{{ $t('trackings') }}
          <select v-model="status" class="form-select" @change="save()">
            <option value="" disabled>-</option>
            <option v-for="s in STATUSES" :key="s" :value="s">{{ $t(`status.${s}`) }}</option>
          </select>
        </label>
        <label class="form-label">{{ $t('notes') }}<textarea v-model="notes" class="form-control" rows="3" /></label>
        <div class="d-flex gap-2">
          <button type="button" class="btn btn-primary btn-sm" @click="save()">{{ $t('save') }}</button>
          <button v-if="status" type="button" class="btn btn-outline-danger btn-sm" @click="remove">{{ $t('remove') }}</button>
        </div>
      </div>
    </aside>
  </div>
</template>

<style scoped src="../assets/css/offer-detail.css"></style>
