<template>
<div>
    <h1 class="my-4">Results</h1>
    <SearchBar
      v-model="searchQuery"
      placeholder="Search results by name..."
      @search="searchResults"
      @clear="clearSearchBar"
      @input="filterAndPaginate"
    />
    <div class="row">
    <!-- Iterate over race results -->
    <div
        v-for="race in paginatedResults"
        :key="race.id"
        class="col-md-4"
    >
        <div class="card mb-4 shadow-sm">
        <div class="card-body">
            <h5 class="card-title">{{ race.title }}</h5>
            <p class="card-text">{{ race.region }}</p>
            <p class="card-text">{{ formatDate(race.date) }}</p>
            <a
            :href="race.link"
            class="btn btn-primary"
            target="_blank"
            rel="noopener noreferrer"
            >
            View Details
            </a>
        </div>
        </div>
    </div>
    </div>

    <!-- Pagination controls -->
    <div class="d-flex justify-content-center my-4">
    <ul class="pagination">
        <li
        class="page-item"
        :class="{ disabled: currentPage === 1 }"
        >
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
        <li
        class="page-item"
        :class="{ disabled: serverPage === totalServerPages }"
        >
        <button class="page-link" @click="goToNextPage">&#187;</button>
        </li>
    </ul>
    </div>
</div>
</template>

<script>
import { ref, computed } from "vue";
import axios from 'axios';
import SearchBar from './SearchBar.vue';

const fetchNextServerPage = async (page) => {
  try {
    const response = await axios.get(`http://127.0.0.1:5000/api/results`, {
      params: { page },
    });
    return {
      results: response.data.results,
      totalPages: response.data.total_pages
    };
  } catch (error) {
    console.error('Error fetching next server page:', error);
    return { results: [], totalPages: 0 };
  }
};

export default {
    name: "ResultsPage",
    components: {
      SearchBar
    },
    async setup() {
        const allResults = ref([]);
        const filteredResults = ref([]);
        const currentPage = ref(1);
        const serverPage = ref(1);
        const totalServerPages = ref(1);
        const resultsPerPage = 9;
        const searchQuery = ref('');

        const initialData = await fetchNextServerPage(1);
        allResults.value = initialData.results;
        filteredResults.value = [...allResults.value];
        totalServerPages.value = initialData.totalPages;

        const paginatedResults = computed(() => {
            if (!filteredResults.value) return [];

            return filteredResults.value.slice(
                (currentPage.value - 1) * resultsPerPage,
                currentPage.value * resultsPerPage
            );
        });

        const totalPages = computed(() => {
            if (!filteredResults.value) return 0;

            return Math.ceil(filteredResults.value.length / resultsPerPage);
        });

        const goToPage = (page) => {
            currentPage.value = page;
        };

        const goToPreviousPage = () => {
            if (currentPage.value > 1) currentPage.value--;
        };

        const goToNextPage = async () => {
            if (currentPage.value >= totalPages.value && serverPage.value < totalServerPages.value) {
                const newResults = await fetchNextServerPage(serverPage.value + 1);
                if (newResults.results && newResults.results.length > 0) {
                    serverPage.value++;
                    allResults.value = allResults.value.concat(newResults.results);
                    totalServerPages.value = newResults.totalPages;
                    resetFilter();
                }
            }

            if (currentPage.value < totalPages.value) {
                goToPage(currentPage.value + 1);
            }
        };

        const searchResults = async () => {
            try {
                const response = await axios.get(`http://127.0.0.1:5000/api/results/search`, {
                    params: { title: searchQuery.value }
                });
                filteredResults.value = response.data.results;
                goToPage(1);
            } catch (error) {
                console.error('Error fetching search results:', error);
            }
        };

        const clearSearchBar = () => {
            resetFilter();
            goToPage(1);
        };

        const resetFilter = () => {
            searchQuery.value = '';
            filteredResults.value = [...allResults.value];
        };

        const filterAndPaginate = () => {
          const lowerCaseFilter = searchQuery.value.toLowerCase();

          if (lowerCaseFilter.length >= 3) {
            filteredResults.value = allResults.value.filter(race =>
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
            filteredResults.value = [...allResults.value];
            return;
          }
          goToPage(1);
        };

        // Format date (similar to Jinja2's datetime formatting)
        const formatDate = (date) => {
            const options = { day: "2-digit", month: "2-digit", year: "numeric" };
            return new Date(date).toLocaleDateString(undefined, options);
        };

        return {
            paginatedResults,
            currentPage,
            serverPage,
            totalPages,
            goToPage,
            goToPreviousPage,
            goToNextPage,
            formatDate,
            searchQuery,
            searchResults,
            clearSearchBar,
            filterAndPaginate,
        };
    },
};
</script>

<style>
/* Add your custom styles here */
</style>