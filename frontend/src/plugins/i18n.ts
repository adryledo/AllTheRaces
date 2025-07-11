import { createI18n } from 'vue-i18n';

export default async function loadI18n() {
    const locale = navigator.language.split('-')[0] || 'en';
    const messages = {
        en: (await import('../locales/en.json')).default,
        es: (await import('../locales/es.json')).default
    };

    const i18n = createI18n({
        legacy: false,
        locale,
        fallbackLocale: 'en',
        messages
    });

    return i18n;
}