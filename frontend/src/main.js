import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import loadI18n from './plugins/i18n';
import 'bootstrap/dist/css/bootstrap.min.css';
import 'bootstrap';
import './assets/styles/gallery-common.css';
import 'flag-icons/css/flag-icons.min.css';

loadI18n().then(i18n => {
    createApp(App)
        .use(i18n)
        .use(router)
        .mount('#app');
});