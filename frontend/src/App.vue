<template>
    <div>
        <nav class="navbar custom-navbar navbar-expand-lg">
            <router-link class="navbar-brand d-flex align-items-center gap-2" to="/">
                <img src="/src/assets/images/favicons_blackBG/android-chrome-192x192.png" alt="AllTheRaces Logo" style="height: 3rem; width: 3rem;" />
                {{$t('app.allTheRaces')}}
            </router-link>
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
  background: var(--primary) !important;
  padding-left: 0.5rem !important;
  padding-right: 0.5rem !important;
}
.navbar-brand {
  font-size: 1.3rem;
  letter-spacing: 1px;
  padding-left: 0.5rem;
  color: var(--background) !important;
}
.navbar-nav .nav-link {
  color: var(--background) !important;
  font-weight: 500;
  padding-left: 0.7rem;
  padding-right: 0.7rem;
}
.navbar-nav .nav-link.active, .navbar-nav .nav-link:focus, .navbar-nav .nav-link:hover {
  color: var(--primary-hover) !important;
  background: var(--background);
  border-radius: var(--btn-border-radius);
}
/* Make navbar-toggler icon visible on dark background */
.navbar-toggler {
  border-color: var(--background) !important;
}
.navbar-toggler-icon {
  background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'%3e%3cpath stroke='rgba(255,255,255,0.9)' stroke-width='2' d='M4 7h22M4 15h22M4 23h22'/%3e%3c/svg%3e") !important;
}
@media (max-width: 767px) {
  .navbar-brand {
    font-size: 1.1rem;
    padding-left: 0.2rem;
  }
  .navbar-nav {
    margin-left: auto !important;
    width: 100%;
    display: flex;
    justify-content: flex-end;
    gap: 0.5rem;
    padding-bottom: 0.5rem;
  }
  .navbar-nav .nav-item {
    background: var(--background);
    border-radius: var(--btn-border-radius)
  }
  .navbar-nav .nav-link {
    color: var(--primary) !important;
    padding-left: 0.7rem;
    padding-right: 0.7rem;
    font-size: 1rem;
    text-align: right;
    background: transparent;
    border-radius: var(--btn-border-radius);
    transition: background 0.2s, color 0.2s;
  }
}
</style>
