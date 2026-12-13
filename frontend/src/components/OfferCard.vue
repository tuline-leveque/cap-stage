<script setup lang="ts">
import type { Offer, Status } from '../utils/types'

defineProps<{ offer: Offer; status?: Status }>()
defineEmits<{ save: [] }>()
</script>

<template>
  <article class="card offer-card mb-3">
    <div class="card-body">
      <h2 class="h5 card-title">{{ offer.title ?? $t('missing') }}</h2>
      <p class="text-body-secondary mb-2">{{ offer.company_name ?? $t('missing') }}, {{ offer.city ?? $t('missing') }}<span v-if="offer.distance_km != null"> ({{ offer.distance_km }} km)</span></p>
      <p class="d-flex flex-wrap gap-2">
        <span class="badge text-bg-primary">{{ offer.contract_type ? $t(offer.contract_type) : $t('missing') }}</span>
        <span class="badge text-bg-light border">{{ offer.duration_months ? $t('months', { n: offer.duration_months }) : $t('missing') }}</span>
        <span class="badge text-bg-light border">{{ offer.salary_monthly_min ? $t('pay', { n: offer.salary_monthly_min }) : $t('missing') }}</span>
      </p>
      <div class="d-flex flex-wrap gap-2 align-items-center">
        <RouterLink class="btn btn-primary btn-sm" :to="`/offres/${offer.id}`">{{ $t('detail') }}</RouterLink>
        <span v-if="status" class="badge text-bg-success">{{ $t(`status.${status}`) }}</span>
        <button v-else type="button" class="btn btn-outline-primary btn-sm" @click="$emit('save')">{{ $t('save') }}</button>
      </div>
    </div>
  </article>
</template>
