<template>
    <div>
        <nav class="navbar navbar-expand-lg navbar-light bg-light">
            <router-link class="navbar-brand" to="/">{{$t('app.allTheRaces')}}</router-link>
            <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item"><router-link class="nav-link" to="/">{{$t('app.home')}}</router-link></li>
                    <li class="nav-item"><router-link class="nav-link" to="/inscriptions">{{$t('app.inscriptions')}}</router-link></li>
                    <li class="nav-item"><router-link class="nav-link" to="/results">{{$t('app.results')}}</router-link></li>
                </ul>
                <div class="ms-auto d-flex align-items-center">
                  <select v-model="$i18n.locale" class="form-select form-select-sm ms-3" style="width: auto;">
                    <option value="en">EN</option><!--  TODO: Add flag icons -->
                    <option value="es">ES</option>
                  </select>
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
export default {
    name: "App",
    setup() {
      useI18n();
    }
};
</script>

<!-- TODO Fix navbar. It does not expand on mobile devices -->