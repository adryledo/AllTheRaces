<template>
    <div>
        <nav class="navbar navbar-expand-lg navbar-light bg-light">
            <router-link class="navbar-brand" to="/">{{$t('app.allTheRaces')}}</router-link>
            <button class="navbar-toggler" type="button" @click="isNavCollapsed = !isNavCollapsed" :aria-expanded="isNavCollapsed ? 'true' : 'false'" aria-label="Toggle navigation">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" :class="{ show: isNavCollapsed }" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item"><router-link class="nav-link" to="/inscriptions" @click="isNavCollapsed = false">{{$t('app.inscriptions')}}</router-link></li>
                    <li class="nav-item"><router-link class="nav-link" to="/results" @click="isNavCollapsed = false">{{$t('app.results')}}</router-link></li>
                </ul>
                <div class="ms-auto d-flex align-items-center">
                  <LanguageSelector />
                </div>
            </div>
        </nav>
        <div class="container">
            <Suspense>
                <template #fallback>
                    <div class="d-flex justify-content-center my-5">
                        <div class="spinner-border text-primary" role="status">
                            <span class="visually-hidden">{{$t('app.loading')}}</span>
                        </div>
                    </div>
                </template>
                <template #default>
                    <router-view />
                </template>
            </Suspense>
        </div>
    </div>
</template>

<script>
import { useI18n } from 'vue-i18n';
import LanguageSelector from './components/LanguageSelector.vue';
export default {
    name: "App",
    components: { LanguageSelector },
    data() {
      return {
        isNavCollapsed: false
      };
    },
    setup() {
      useI18n();
    }
};
</script>
<style>
.custom-navbar {
  border-bottom: 1.5px solid var(--border-light);
  background: var(--background) !important;
}
.navbar-brand {
  font-size: 1.3rem;
  letter-spacing: 1px;
  padding-left: 0.5rem;
}
.navbar-nav .nav-link {
  color: var(--text-main) !important;
  font-weight: 500;
  padding-left: 0.7rem;
  padding-right: 0.7rem;
}
.navbar-nav .nav-link.active, .navbar-nav .nav-link:focus, .navbar-nav .nav-link:hover {
  color: var(--primary-hover) !important;
  background: #f4f4f4;
  border-radius: 0.5rem;
}
@media (max-width: 767px) {
  .navbar-brand {
    font-size: 1.1rem;
    padding-left: 0.2rem;
  }
  .navbar-nav .nav-link {
    padding-left: 0.5rem;
    padding-right: 0.5rem;
    font-size: 1rem;
  }
  .custom-navbar {
    padding-left: 0.2rem !important;
    padding-right: 0.2rem !important;
  }
}
</style>
