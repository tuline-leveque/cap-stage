<script setup lang="ts">
import { STATUSES, type Status, type Tracking } from '../utils/types'

defineProps<{ tracking: Tracking }>()
const emit = defineEmits<{ change: [status: Status]; remove: [] }>()
const onChange = (e: Event) => emit('change', (e.target as HTMLSelectElement).value as Status)
</script>

<template>
  <article class="card mb-3">
    <div class="card-body row g-3 align-items-center">
      <div class="col-md-6">
        <h2 class="h5 mb-1">{{ tracking.offer.title ?? $t('missing') }}</h2>
        <p class="mb-0 text-body-secondary">{{ tracking.offer.company_name }}
          <span v-if="tracking.offer.status === 'expired'" class="badge text-bg-danger">{{ $t('expired') }}</span></p>
        <small v-if="tracking.notes">{{ tracking.notes }}</small>
      </div>
      <div class="col-md-3">
        <select class="form-select" :value="tracking.status" :aria-label="$t('trackings')" @change="onChange">
          <option v-for="s in STATUSES" :key="s" :value="s">{{ $t(`status.${s}`) }}</option>
        </select>
      </div>
      <div class="col-md-3 d-flex gap-2 justify-content-md-end">
        <RouterLink v-if="tracking.offer.status !== 'expired'" class="btn btn-outline-primary btn-sm" :to="`/offres/${tracking.offer.id}`">{{ $t('detail') }}</RouterLink>
        <button type="button" class="btn btn-outline-danger btn-sm" @click="$emit('remove')">{{ $t('remove') }}</button>
      </div>
    </div>
  </article>
</template>
