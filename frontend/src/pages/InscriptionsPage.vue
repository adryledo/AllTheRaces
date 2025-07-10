<template>
  <GalleryPage
    :title="$t('inscriptions.title')"
    :searchPlaceholder="$t('inscriptions.searchPlaceholder')"
    :fetchPage="fetchPage"
    :searchApi="searchApi"
    :itemsPerPage="9"
  >
    <template #item="{ item }">
      <div :key="item.id" class="race-card">
        <div class="mb-4 shadow-sm race-modern-card">
          <div class="race-card-body">
            <div class="race-card-header">
              <div class="race-date-block">
                <div class="race-date-month">{{ new Date(item.date).toLocaleString($i18n.locale, { month: 'short' }).toUpperCase() }}</div>
                <div class="race-date-day">{{ new Date(item.date).getDate() }}</div>
              </div>
              <div class="race-title-loc">
                <div class="race-title">{{ item.title }}</div>
                <div class="race-location"><span class="race-location-icon">📍</span> {{ item.city }}</div>
              </div>
            </div>
            <div class="race-tags">
              <span v-if="item.sport" class="race-tag">{{ item.sport }}</span>
              <span v-if="item.region && item.region.name" class="race-tag">{{ item.region.name }}</span>
            </div>
            <div class="race-card-action">
              <a :href="item.link" class="btn button-primary" target="_blank">
                {{$t('inscriptions.viewDetails')}} <span class="race-details-arrow">→</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </template>
  </GalleryPage>
</template>

<script>
import axios from 'axios';
import GalleryPage from '../components/GalleryPage.vue';

const baseURL = import.meta.env.VITE_BACKEND_URL;

export default {
  name: 'InscriptionsPage',
  components: { GalleryPage },
  setup() {
    const fetchPage = async (page) => {
      try {
        const response = await axios.get(`${baseURL}/api/inscriptions`, {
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
        const response = await axios.get(`${baseURL}/api/inscriptions/search`, {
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

<style scoped>
@import '../assets/styles/gallery-card.css';
</style>
