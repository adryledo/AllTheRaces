import { createI18n } from 'vue-i18n';

const locale = navigator.language.split('-')[0] || 'en';
const messages = {
    en: await import('../locales/en.json').then(m => m.default),
    es: await import('../locales/es.json').then(m => m.default)
};

const i18n = createI18n({
    legacy: false,
    locale,
    fallbackLocale: 'en',
    messages
});


export default i18n;