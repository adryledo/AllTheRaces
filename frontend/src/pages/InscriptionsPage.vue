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
        <div
          class="mb-4 shadow-sm race-modern-card"
          @click="openLink(item.link)"
          style="cursor: pointer;"
          tabindex="0"
          @keydown.enter="openLink(item.link)"
          @keydown.space.prevent="openLink(item.link)"
        >
          <div v-if="item.posterUrl" class="race-card-thumbnail">
            <img :src="item.posterUrl" alt="Race poster" class="race-poster-img" loading="lazy" />
          </div>
          <div class="race-card-body">
            <div class="race-card-header">
              <div class="race-date-block">
                <div class="race-date-month">{{ item.formattedDate.month }}</div>
                <div class="race-date-day">{{ item.formattedDate.day }}</div>
              </div>
              <div class="race-title-loc">
                <div class="race-title">{{ item.title }}</div>
                <div class="race-location"><span class="race-location-icon">📍</span> {{ item.city }}</div>
              </div>
            </div>
            <div class="race-tags">
              <span v-for="sport in Array.isArray(item.sport) ? item.sport : [item.sport]" class="race-tag">{{ getSportLabel(sport) }}</span>
              <span v-if="item.region && item.region.name" class="race-tag">{{ item.region.name }}</span>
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
import { useI18n } from 'vue-i18n';

const baseURL = import.meta.env.VITE_BACKEND_URL;

export default {
  name: 'InscriptionsPage',
  components: { GalleryPage },
  setup() {
    const { locale } = useI18n();

    const fetchPage = async (page) => {
      try {
        const response = await axios.get(`${baseURL}/api/inscriptions`, {
          params: { page },
        });
        return {
          items: response.data.inscriptions.map (item => ({
            ...item,
            formattedDate: formatRaceDate(item.date, locale.value)
          })),
          totalPages: response.data.total_pages
        };
      } catch (error) {
        console.error('Error fetching next server page:', error);
        return { items: [], totalPages: 0 };
      }
    };
    const searchApi = async (query, regions = [], sports = []) => {
      try {
        const response = await axios.get(`${baseURL}/api/inscriptions/search`, {
          params: {
            title: query,
            regions: Array.isArray(regions)
              ? regions.map(region => typeof region === 'string' ? region : region.regionId).join(',')
              : '',
            sports: Array.isArray(sports)
              ? sports.map(sport => typeof sport === 'number' ? sport : sport.sportId).join(',')
              : ''
          },
        });
        return response.data.inscriptions.map(item => ({
          ...item,
          formattedDate: formatRaceDate(item.date, locale.value)
        }));
      } catch (error) {
        console.error('Error searching races:', error);
        return [];
      }
    };
    const openLink = (url) => {
      if (url) window.open(url, '_blank', 'noopener');
    };
    return { fetchPage, searchApi, openLink };
  },
  methods: {
    getSportLabel(sportCode) {
      if (sportCode === null || sportCode === undefined) {
        return this.$t('sports.0');
      }

      return this.$t(`sports.${sportCode}`) || this.$t('sports.0');
    }
  }
};

const formatRaceDate = (date, locale) => {
  const d = new Date(date)
  return {
    month: d.toLocaleString(locale, { month: 'short' }).toUpperCase(),
    day: d.getDate()
  }
}

</script>

<style scoped>
@import '../assets/styles/gallery-card.css';
</style>
