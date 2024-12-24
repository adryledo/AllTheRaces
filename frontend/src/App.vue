<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-light bg-light">
      <router-link class="navbar-brand" to="/">AllTheRaces</router-link>
      <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav">
          <li class="nav-item"><router-link class="nav-link" to="/">Home</router-link></li>
          <li class="nav-item"><router-link class="nav-link" to="/inscriptions">Inscriptions</router-link></li>
          <li class="nav-item"><router-link class="nav-link" to="/results">Results</router-link></li>
        </ul>
      </div>
    </nav>
    <div class="container">
      <Suspense>
        <template #fallback>
          <div class="d-flex justify-content-center my-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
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
export default {
  name: "App",
};
</script>

<style>
.card {
  height: 250px;
}
.card-body {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
</style>
  