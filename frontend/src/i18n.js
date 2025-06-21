import { createI18n } from 'vue-i18n';

const messages = {
  en: {
    // TODO https://vue-i18n.intlify.dev/guide/integrations/nuxt3.html#externalize-locale-resources
    app: {
      home: 'Home',
      inscriptions: 'Inscriptions',
      results: 'Results',
      allTheRaces: 'AllTheRaces',
      loading: 'Loading...'
    },
    landing: {
      welcome: 'Welcome to AllTheRaces',
      inscriptions: 'Inscriptions',
      results: 'Results'
    },
    inscriptions: {
      title: 'Inscriptions',
      searchPlaceholder: 'Search races by name...',
      roadRace: 'Road Race',
      popular: 'Popular',
      viewDetails: 'View Details'
    },
    results: {
      title: 'Results',
      searchPlaceholder: 'Search results by name...',
      result: 'Result',
      official: 'Official',
      viewDetails: 'View Details'
    },
    search: {
      placeholder: 'Search...',
      search: 'Search',
      clear: 'Clear'
    }
  },
  es: {
    app: {
      home: 'Inicio',
      inscriptions: 'Inscripciones',
      results: 'Clasificaciones',
      allTheRaces: 'AllTheRaces',
      loading: 'Cargando...'
    },
    landing: {
      welcome: 'Bienvenido a AllTheRaces',
      inscriptions: 'Inscripciones',
      results: 'Clasificaciones'
    },
    inscriptions: {
      title: 'Inscripciones',
      searchPlaceholder: 'Buscar carreras por nombre...',
      roadRace: 'Carrera de Ruta',
      popular: 'Popular',
      viewDetails: 'Ver Detalles'
    },
    results: {
      title: 'Clasificaciones',
      searchPlaceholder: 'Buscar carreras por nombre...',
      result: 'Clasificación',
      official: 'Oficial',
      viewDetails: 'Ver Detalles'
    },
    search: {
      placeholder: 'Buscar...',
      search: 'Buscar',
      clear: 'Limpiar'
    }
  }
};

const i18n = createI18n({
  legacy: false,
  locale: navigator.language.split('-')[0], // e.g., 'en' or 'es'
  fallbackLocale: 'en',
  messages
});

export default i18n;
