<template>
  <div class="gallery-hero">
    <div class="gallery-hero-content">
      <h1 class="gallery-title">{{ title }}</h1>
      <SearchBar
        v-model="searchQuery"
        v-model:selectedRegions="selectedRegions"
        v-model:selectedSports="selectedSports"
        :placeholder="searchPlaceholder"
        @search="searchItems"
        @clear="clearSearchBar"
        @input="filterAndPaginate"
        class="gallery-searchbar"
        :disableFilters="disableFilters"
      />
    </div>
  </div>
  <div class="gallery-container">
    <div class="row gallery-row">
      <slot name="item" v-for="item in paginatedItems" :item="item" :key="item.id"></slot>
    </div>
    <!-- Desktop Pagination -->
    <PaginationControls
      v-if="!isMobile"
      :currentPage="currentPage"
      :totalPages="totalPages"
      :serverPage="serverPage"
      :totalServerPages="totalServerPages"
      @previous="goToPreviousPage"
      @next="goToNextPage"
      @goto="goToPage"
      class="gallery-pagination"
    />
    <!-- Mobile Infinite Scroll -->
    <div v-if="isMobile && showGoTop" class="go-top-btn" @click="scrollToTop">↑</div>
    <div ref="infiniteScrollTrigger" v-if="isMobile && !isLoading && hasMorePages" style="height: 40px;"></div>
    <div v-if="isMobile && isLoading" class="d-flex justify-content-center my-3">
      <div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>
    </div>
  </div>
</template>

<script setup>
import SearchBar from './SearchBar.vue';
import PaginationControls from './PaginationControls.vue';
import usePaginatedSearch from '../utils/usePaginatedSearch';
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue';

const props = defineProps({
  title: { type: String, required: true },
  searchPlaceholder: { type: String, default: 'Search...' },
  fetchPage: { type: Function, required: true },
  searchApi: { type: Function, required: true },
  itemsPerPage: { type: Number, default: 9 },
  disableFilters: { type: Boolean, default: false }
});

const selectedRegions = ref([]);
const selectedSports = ref([]);

const isMobile = computed(() => window.innerWidth < 768);
const isLoading = ref(false);
const hasMorePages = ref(true);
const showGoTop = ref(false);
const infiniteScrollTrigger = ref(null);

const {
  searchQuery,
  currentPage,
  serverPage,
  paginatedItems,
  totalPages,
  goToPage,
  goToPreviousPage,
  goToNextPage,
  searchItems,
  clearSearchBar,
  filterAndPaginate,
  init,
  totalServerPages
} = usePaginatedSearch({
  fetchPage: props.fetchPage,
  searchApi: props.searchApi,
  itemsPerPage: props.itemsPerPage,
  selectedRegions,
  selectedSports
});

// Infinite scroll for mobile (debounced, only one page per scroll event)
let loadingNextPage = false;
let debounceTimeout = null;
let hasTriggeredOnce = false; // 👈 Only allow one load per threshold pass

const handleScroll = () => {
  if (
    !isMobile.value ||
    isLoading.value ||
    !hasMorePages.value ||
    loadingNextPage ||
    hasTriggeredOnce // 👈 Exit if already triggered
  ) return;

  if (debounceTimeout) clearTimeout(debounceTimeout);
  debounceTimeout = setTimeout(() => {
    const trigger = infiniteScrollTrigger.value;
    if (!trigger) return;

    const rect = trigger.getBoundingClientRect();
    if (rect.top < window.innerHeight + 0) {
      hasTriggeredOnce = true; // 👈 Lock until next scroll
      loadingNextPage = true;
      isLoading.value = true;

      goToNextPage().then(async () => {
        await nextTick();
        isLoading.value = false;
        hasMorePages.value = serverPage.value < totalServerPages.value;
        loadingNextPage = false;
      });
    }
  }, 200);
};


const scrollListener = () => {
  const trigger = infiniteScrollTrigger.value;
  if (trigger) {
    const rect = trigger.getBoundingClientRect();
    if (rect.top > window.innerHeight + 0) {
      hasTriggeredOnce = false; // 👈 Reset only when user scrolls past
    }
  }

  handleScroll();
  showGoTop.value = window.scrollY > 300;
};


const scrollToTop = () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

onMounted(() => {
  init();
  if (isMobile.value) {
    window.addEventListener('scroll', scrollListener);
  }
});
onUnmounted(() => {
  if (isMobile.value) {
    window.removeEventListener('scroll', scrollListener);
  }
});
</script>

<style scoped>
.go-top-btn {
  position: fixed;
  bottom: 2.5rem;
  right: 1.5rem;
  z-index: 100;
  background: var(--primary);
  color: var(--card-bg);
  border-radius: 50%;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  box-shadow: var(--card-shadow-strong);
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}
.go-top-btn:hover {
  background: var(--primary-hover);
  color: #fff;
}
</style>
