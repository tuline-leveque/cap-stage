import { createRouter, createWebHistory } from 'vue-router'
import OfferDetailView from '../views/OfferDetailView.vue'
import OffersView from '../views/OffersView.vue'
import TrackingsView from '../views/TrackingsView.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: OffersView },
    { path: '/offres/:id', component: OfferDetailView },
    { path: '/suivis', component: TrackingsView },
  ],
})
