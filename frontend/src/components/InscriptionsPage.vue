<template>
  <GalleryPage
    title="Inscriptions"
    searchPlaceholder="Search races by name..."
    :fetchPage="fetchPage"
    :searchApi="searchApi"
    :itemsPerPage="9"
  >
    <template #item="{ item }">
      <div :key="item.id" class="col-md-4 race-card">
        <div class="card mb-4 shadow-sm">
          <div class="card-body">
            <h5 class="card-title">{{ item.title }}</h5>
            <p class="card-text">{{ item.region }}</p>
            <p class="card-text">{{ new Date(item.date).toLocaleDateString() }}</p>
            <a :href="item.link" class="btn btn-primary" target="_blank">View Details</a>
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
  name: 'InscriptionsPage',
  components: { GalleryPage },
  setup() {
    const fetchPage = async (page) => {
      try {
        const response = await axios.get(`http://127.0.0.1:5000/api/inscriptions`, {
          params: { page },
        });
        return {
          items: response.data.inscriptions,
          totalPages: response.data.total_pages
        };
      } catch (error) {
        console.error('Error fetching next server page:', error);
        return { items: [], totalPages: 0 };
      }
    };
    const searchApi = async (query) => {
      try {
        const response = await axios.get(`http://127.0.0.1:5000/api/inscriptions/search`, {
          params: { title: query },
        });
        return response.data.inscriptions;
      } catch (error) {
        console.error('Error searching races:', error);
        return [];
      }
    };
    return { fetchPage, searchApi };
  }
};
</script>