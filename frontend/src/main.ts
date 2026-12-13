import { createApp } from 'vue'
import { createI18n } from 'vue-i18n'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import fr from './fr.json'
import Detail from './views/Detail.vue'
import Offers from './views/Offers.vue'
import Trackings from './views/Trackings.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Offers },
    { path: '/offres/:id', component: Detail },
    { path: '/suivis', component: Trackings },
  ],
})
createApp(App).use(router).use(createI18n({ legacy: false, locale: 'fr', messages: { fr } })).mount('#app')
