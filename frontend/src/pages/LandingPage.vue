<template>
  <div class="gallery-hero">
    <div class="gallery-hero-content">
      <h1 class="gallery-title">{{$t('landing.welcome')}}</h1>
      <div class="row landing-btn-row">
        <div class="col-12 col-md-6 mb-3 mb-md-0 d-flex justify-content-center">
          <router-link to="/inscriptions" class="btn button-section w-100">{{$t('landing.inscriptions')}}</router-link>
        </div>
        <div class="col-12 col-md-6 d-flex justify-content-center">
          <router-link to="/results" class="btn button-section w-100">{{$t('landing.results')}}</router-link>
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
<style scoped>
.landing-btn-row {
  margin-top: 1.5rem;
  margin-bottom: 1.5rem;
}
.button-section {
  min-width: 180px;
  max-width: 350px;
}
@media (max-width: 767px) {
  .button-section {
    min-width: 100%;
    max-width: 100%;
  }
}
</style>
