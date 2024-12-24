<template>
  <div class="text-center">
    <h1 class="my-4">Welcome to AllTheRaces</h1>
    <div class="row">
      <div class="col-md-6">
        <router-link to="/inscriptions" class="btn btn-primary btn-lg">Inscriptions</router-link>
      </div>
      <div class="col-md-6">
        <router-link to="/results" class="btn btn-secondary btn-lg">Results</router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "LandingPage",
};
</script>
  