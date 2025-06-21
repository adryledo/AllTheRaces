<template>
  <div class="gallery-hero">
    <div class="gallery-hero-content">
      <h1 class="gallery-title">{{$t('landing.welcome')}}</h1>
      <div class="row">
        <div class="col-md-6">
          <router-link to="/inscriptions" class="btn button-section">{{$t('landing.inscriptions')}}</router-link>
        </div>
        <div class="col-md-6">
          <router-link to="/results" class="btn button-section">{{$t('landing.results')}}</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "LandingPage",
};
</script>
