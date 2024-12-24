<template>
  <div>
    <h1 class="my-4">Inscriptions</h1>
    <div class="mb-4">
      <input
        v-model="searchQuery"
        @input="filterAndPaginate"
        @keyup.enter="searchRaces"
        type="text"
        class="form-control"
        placeholder="Search races by name..."
      />
      <button class="btn btn-primary mt-2" @click="searchRaces">Search</button>
      <button class="btn btn-primary mt-2" @click="clearSearchBar">Clear</button>
    </div>

    <div class="row">
      <div
        v-for="race in paginatedRaces"
        :key="race.id"
        class="col-md-4 race-card"
      >
        <div class="card mb-4 shadow-sm">
          <div class="card-body">
            <h5 class="card-title">{{ race.title }}</h5>
            <p class="card-text">{{ race.region }}</p>
            <p class="card-text">{{ new Date(race.date).toLocaleDateString() }}</p>
            <a :href="race.link" class="btn btn-primary" target="_blank">View Details</a>
          </div>
        </div>
      </div>
    </div>

    <div class="d-flex justify-content-center my-3">
      <nav aria-label="Pagination">
        <ul class="pagination">
          <li class="page-item">
            <button class="page-link" @click="goToPreviousPage">&#171;</button>
          </li>
          <li
            v-for="page in totalPages"
            :key="page"
            class="page-item"
            :class="{ active: currentPage === page }"
          >
            <button class="page-link" @click="goToPage(page)">{{ page }}</button>
          </li>
          <li class="page-item">
            <button class="page-link" @click="goToNextPage">&#187;</button>
          </li>
        </ul>
      </nav>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue';
import axios from 'axios';

const fetchNextServerPage = async (page) => {
  try {
    const response = await axios.get(`http://127.0.0.1:5000/api/inscriptions`, {
      params: { page },
    });
    return response.data.inscriptions;
  } catch (error) {
    console.error('Error fetching next server page:', error);
    return [];
  }
};

export default {
  name: 'InscriptionsPage',
  async setup() {
    const allRaces = ref(await fetchNextServerPage(1) || []);
    const filteredRaces = ref([...allRaces.value]); // Copy initial races to filteredRaces
    const searchQuery = ref('');
    const currentPage = ref(1);
    const serverPage = ref(1);
    const racesPerPage = 9;

    const paginatedRaces = computed(() => {
      if (!filteredRaces.value) return [];

      return filteredRaces.value.slice(
        (currentPage.value - 1) * racesPerPage,
        currentPage.value * racesPerPage
      );
    });

    const totalPages = computed(() => {
      if (!filteredRaces.value) return 0;

      return Math.ceil(filteredRaces.value.length / racesPerPage);
    });

    const searchRaces = async () => {
      try {
        const response = await axios.get(`http://127.0.0.1:5000/api/inscriptions/search`, {
          params: { title: searchQuery.value },
        });
        filteredRaces.value = response.data.inscriptions;
        goToPage(1);
      } catch (error) {
        console.error('Error searching races:', error);
      }
    };

    const clearSearchBar = () => {
      resetFilter();
      goToPage(1);
    };

    const resetFilter = () => {
      searchQuery.value = '';
      filteredRaces.value = [...allRaces.value];
    };

    const goToPage = (page) => {
      currentPage.value = page;
    };

    // Filter races and reset pagination
    const filterAndPaginate = () => {
      const lowerCaseFilter = searchQuery.value.toLowerCase();

      if (lowerCaseFilter.length >= 3) {
        filteredRaces.value = allRaces.value.filter(race =>
          race.title
            .toLowerCase()
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .includes(
              lowerCaseFilter
                .normalize('NFD')
                .replace(/[\u0300-\u036f]/g, '')
            )
        );
      } else {
        filteredRaces.value = [...allRaces.value];
      }

      goToPage(1);
    };

    const goToPreviousPage = () => {
      if (currentPage.value > 1) currentPage.value--;
    };

    const goToNextPage = async () => {
      if (currentPage.value >= totalPages.value) {
        const newRaces = await fetchNextServerPage(serverPage.value + 1);
        if (newRaces && newRaces.length > 0) {
          serverPage.value++;
          allRaces.value = allRaces.value.concat(newRaces);
          // filteredRaces.value = allRaces.value;
          resetFilter();
        }
      }

      goToPage(currentPage.value + 1);
      // if (filteredRaces.value) {
      //   currentPage.value++;
      // }
    };

    return {
      searchQuery,
      currentPage,
      serverPage,
      paginatedRaces,
      totalPages,
      goToPage,
      goToPreviousPage,
      goToNextPage,
      searchRaces,
      clearSearchBar,
      filterAndPaginate
    };
  }
};
</script>