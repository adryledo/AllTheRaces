<template>
  <div class="text-center">
    <h1 class="my-4">Welcome to AllTheRaces</h1>
    <div class="row">
      <div class="col-md-6">
        <router-link to="/inscriptions" class="btn button-section btn-lg">Inscriptions</router-link>
      </div>
      <div class="col-md-6">
        <router-link to="/results" class="btn button-section btn-lg">Results</router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "LandingPage",
};
</script>
  