<template>
  <div class="gallery-hero">
    <div class="gallery-hero-content gallery-hero-content--overlay">
      <div class="row landing-btn-row">
        <div class="col-12 col-md-6 mb-3 mb-md-0 d-flex justify-content-center landing-btn-col">
          <router-link to="/inscriptions" class="btn button-section">{{$t('landing.inscriptions')}}</router-link>
        </div>
        <div class="col-12 col-md-6 d-flex justify-content-center landing-btn-col">
          <router-link to="/results" class="btn button-section">{{$t('landing.results')}}</router-link>
        </div>
      </div>
    </div>
  </div>

  <!-- Mobile-only clone placed after the hero -->
  <div class="gallery-hero-content gallery-hero-content--below" aria-hidden="true">
    <div class="row landing-btn-row">
      <div class="col-12 col-md-6 mb-3 mb-md-0 d-flex justify-content-center landing-btn-col">
        <router-link to="/inscriptions" class="btn button-section">{{$t('landing.inscriptions')}}</router-link>
      </div>
      <div class="col-12 col-md-6 d-flex justify-content-center landing-btn-col">
        <router-link to="/results" class="btn button-section">{{$t('landing.results')}}</router-link>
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
  min-height: 200px;
  display: inline-flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: var(--card-bg);
  color: var(--text-main);
  border-radius: var(--card-radius);
  box-shadow: var(--card-shadow);
  border: 2px solid var(--border-accent);
  transition: box-shadow 0.2s, transform 0.2s, border 0.2s;
  padding: 0.5rem 1rem;
  position: relative;
  text-align: center;
  font-size: 2rem;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
  height: auto;
}
.button-section:hover {
  box-shadow: var(--card-shadow-hover);
  border: 2px solid var(--primary-hover);
  background: var(--primary-hover);
  color: var(--card-bg);
  transform: translateY(-4px) scale(1.025);
  z-index: 2;
}
.gallery-hero-content--below { display: none; }

@media (max-width: 767px) {
  .landing-btn-row {
    flex-wrap: wrap;
    display: flex;
    gap: 0.25rem; /* narrowed gap between buttons */
    padding: 0 0.5rem;
  }

  .landing-btn-col {
    flex: 1 1 100%;
    max-width: 100%;
    margin-bottom: 0.75rem;
  }

  .button-section {
    min-height: 100px;
    padding: 0.75rem 1rem;
    font-size: 1.2rem;
    white-space: normal; /* allows multi-line text if needed */
  }
  .gallery-hero-content--overlay { display: none !important; }
  .gallery-hero-content--below {
    display: block;
    width: min(90%, 720px);
    margin: 1rem auto 0;
  }
}
</style>
