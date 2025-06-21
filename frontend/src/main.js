import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import i18n from './plugins/i18n';
import 'bootstrap/dist/css/bootstrap.min.css';
import 'bootstrap';
import './assets/styles/gallery-common.css';
import 'flag-icons/css/flag-icons.min.css';

const app = createApp(App);
app.use(i18n);
app.use(router);
app.mount('#app');
