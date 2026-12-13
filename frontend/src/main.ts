import 'bootstrap/dist/css/bootstrap.min.css'
import './assets/css/global.css'
import { createApp } from 'vue'
import { createI18n } from 'vue-i18n'
import App from './App.vue'
import fr from './locales/fr.json'
import router from './router'

const i18n = createI18n({ legacy: false, locale: 'fr', fallbackLocale: 'fr', messages: { fr } })
createApp(App).use(router).use(i18n).mount('#app')
