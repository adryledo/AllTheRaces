<template>
  <GalleryPage
    title="Results"
    searchPlaceholder="Search results by name..."
    :fetchPage="fetchPage"
    :searchApi="searchApi"
    :itemsPerPage="9"
  >
    <template #item="{ item }">
      <div :key="item.id" class="col-md-4">
        <div class="card mb-4 shadow-sm">
          <div class="card-body">
            <h5 class="card-title">{{ item.title }}</h5>
            <p class="card-text">{{ item.region }}</p>
            <p class="card-text">{{ formatDate(item.date) }}</p>
            <a :href="item.link" class="btn btn-primary" target="_blank" rel="noopener noreferrer">View Details</a>
          </div>
        </div>
      </div>
    </template>
  </GalleryPage>
</template>

<script>
import axios from 'axios';
import GalleryPage from './GalleryPage.vue';

export default {
  name: 'ResultsPage',
  components: { GalleryPage },
  setup() {
    const fetchPage = async (page) => {
      try {
        const response = await axios.get(`http://127.0.0.1:5000/api/results`, {
          params: { page },
        });
        return {
          items: response.data.results,
          totalPages: response.data.total_pages
        };
      } catch (error) {
        console.error('Error fetching next server page:', error);
        return { items: [], totalPages: 0 };
      }
    };
    const searchApi = async (query) => {
      try {
        const response = await axios.get(`http://127.0.0.1:5000/api/results/search`, {
          params: { title: query }
        });
        return response.data.results;
      } catch (error) {
        console.error('Error fetching search results:', error);
        return [];
      }
    };
    const formatDate = (date) => {
      const options = { day: '2-digit', month: '2-digit', year: 'numeric' };
      return new Date(date).toLocaleDateString(undefined, options);
    };
    return { fetchPage, searchApi, formatDate };
  }
};
</script>

<style>
/* Add your custom styles here */
</style>