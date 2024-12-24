<template>
<div>
    <h1 class="my-4">Results</h1>
    <div class="row">
    <!-- Iterate over race results -->
    <div
        v-for="race in results"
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
        <button class="page-link" @click="goToPreviousPage">&#171; Prev</button>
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
        :class="{ disabled: currentPage === totalPages }"
        >
        <button class="page-link" @click="goToNextPage">Next &#187;</button>
        </li>
    </ul>
    </div>
</div>
</template>

<script>
import { ref, computed } from "vue";
import axios from 'axios';

export default {
    name: "ResultsPage",
    setup() {
        const results = ref(window.initialData || []);
        const currentPage = ref(1);
        const resultsPerPage = 9;

        // Total pages based on results
        const totalPages = computed(() =>
            Math.ceil(results.value.length / resultsPerPage)
        );

        // Paginated results for the current page
        const paginatedResults = computed(() => {
            const start = (currentPage.value - 1) * resultsPerPage;
            const end = currentPage.value * resultsPerPage;
            return results.value.slice(start, end);
        });

        const goToPage = (page) => {
            if (page > 0 && page <= totalPages.value) {
                currentPage.value = page;
            }
        };

        const goToPreviousPage = () => {
            if (currentPage.value > 1) currentPage.value--;
        };

        const goToNextPage = () => {
            if (currentPage.value < totalPages.value) currentPage.value++;
        };

        // Format date (similar to Jinja2's datetime formatting)
        const formatDate = (date) => {
            const options = { day: "2-digit", month: "2-digit", year: "numeric" };
            return new Date(date).toLocaleDateString(undefined, options);
        };

        const fetchResults = async () => {
            try {
                const response = await axios.get("/api/results");
                results.value = response.data;
            } catch (error) {
                console.error("Error fetching results:", error);
            }
        };

        return {
        results: paginatedResults,
        currentPage,
        totalPages,
        goToPage,
        goToPreviousPage,
        goToNextPage,
        formatDate,
        };
    },
};
</script>

<style>
/* Add your custom styles here */
</style>
  