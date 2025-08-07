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
    <!-- DEBUG: Infinite scroll state (visible) -->
    <div id="debug-infinite-scroll-state" style="background: #ffe0e0; color: #900; padding: 8px; font-size: 0.9em;">
      visibleMobileItems: {{ visibleMobileItems.length }} | allItems: {{ allItems.length }} | serverPage: {{ serverPage }} | totalServerPages: {{ totalServerPages }} | currentMobilePages: {{ currentMobilePages }}
    </div>
    <div class="row gallery-row">
      <slot
        name="item"
        v-for="(item, idx) in isMobile ? visibleMobileItems : paginatedItems"
        :item="item"
        :key="item.id"
      ></slot>
    </div>
    <!-- Move sentinel outside the slot loop to ensure it is always rendered if conditions are met -->
    <div v-if="isMobile && (visibleMobileItems.length < allItems.length || serverPage < totalServerPages)" data-testid="infinite-scroll-sentinel" style="height: 40px; border: 2px solid red; background: rgba(255,0,0,0.1); display: flex; align-items: center; justify-content: center; font-weight: bold; color: red;">
      SENTINEL DEBUG: visibleMobileItems={{ visibleMobileItems.length }} allItems={{ allItems.length }} serverPage={{ serverPage }} totalServerPages={{ totalServerPages }} currentMobilePages={{ currentMobilePages }}
      <button @click="manualLoadMore" style="margin-left: 16px; padding: 2px 8px; font-size: 0.9em;">Load More (debug)</button>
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
import { ref, onMounted, onUnmounted, computed, nextTick, watch } from 'vue';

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

const windowWidth = ref(window.innerWidth);
const isMobile = computed(() => windowWidth.value < 768);

function handleResize() {
  windowWidth.value = window.innerWidth;
}
const isLoading = ref(false);
const hasMorePages = ref(true);
const showGoTop = ref(false);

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
  totalServerPages,
  allItems,
  visibleMobileItems,
  goToNextMobilePage,
  currentMobilePages
} = usePaginatedSearch({
  fetchPage: props.fetchPage,
  searchApi: props.searchApi,
  itemsPerPage: props.itemsPerPage,
  selectedRegions,
  selectedSports
});

function manualLoadMore() {
  // Debug: manually trigger next memory page
  // eslint-disable-next-line no-console
  console.log('[DEBUG] Manual Load More clicked');
  goToNextMobilePage();
}




// --- Infinite Scroll (Mobile) ---



let observer = null;
let observerLocked = false;
let observerAttached = false;
let sentinelWasVisible = false;
const hasUserScrolled = ref(false);

// Only disconnect observer in watcher if not mobile or user hasn't scrolled
watch([visibleMobileItems, allItems], async () => {
  if (!isMobile.value || !hasUserScrolled.value) {
    observer?.disconnect();
  }
});


const createObserver = () => {
  if (observer) observer.disconnect();
  observer = new IntersectionObserver(async (entries) => {
    const entry = entries[0];
    // eslint-disable-next-line no-console
    if (entry && entry.isIntersecting && !isLoading.value && !observerLocked) {
      observerLocked = true;
      observer.disconnect();
      observerAttached = false; // Allow re-attachment after next scroll
      const sentinel = entry.target;
      const prevBottom = sentinel.getBoundingClientRect().bottom;
      isLoading.value = true;
      // eslint-disable-next-line no-console
      console.log('[DEBUG] Calling goToNextMobilePage');
      let revealed = goToNextMobilePage();
      await nextTick();
      await nextTick();
      let newSentinel = document.querySelector('[data-testid="infinite-scroll-sentinel"]');
      if (!revealed && serverPage.value < totalServerPages.value) {
        // eslint-disable-next-line no-console
        console.log('[DEBUG] Fetching next server page');
        await goToNextPage();
        await nextTick();
        revealed = goToNextMobilePage();
        await nextTick();
        await nextTick();
        newSentinel = document.querySelector('[data-testid="infinite-scroll-sentinel"]');
      }
      isLoading.value = false;
      hasMorePages.value = (visibleMobileItems.value.length < allItems.value.length) || (serverPage.value < totalServerPages.value);
      const newLast = document.querySelector('[data-testid="infinite-scroll-sentinel"]');
      if (newLast) {
        const newBottom = newLast.getBoundingClientRect().bottom;
        window.scrollBy({ top: newBottom - prevBottom });
        // Force sentinel out of view so user must scroll again
        setTimeout(() => {
          window.scrollBy({ top: -100, behavior: 'auto' });
        }, 0);
      }
      observerLocked = false;
    }
  }, { threshold: 0.1 });
};


const isSentinelVisible = () => {
  const sentinel = document.querySelector('[data-testid="infinite-scroll-sentinel"]');
  if (!sentinel) return false;
  const rect = sentinel.getBoundingClientRect();
  return rect.top < window.innerHeight && rect.bottom > 0;
};


const onScroll = () => {
  showGoTop.value = window.scrollY > 300;
  hasUserScrolled.value = true;
  if (observerLocked) observerLocked = false;
  if (!isMobile.value) return;
  const nowVisible = isSentinelVisible();
  // Only attach observer if sentinel was not visible and now is visible (scroll into view)
  if (!observerAttached && !sentinelWasVisible && nowVisible) {
    nextTick(() => {
      const sentinel = document.querySelector('[data-testid="infinite-scroll-sentinel"]');
      if (sentinel) {
        if (!observer) createObserver();
        observer.disconnect();
        observer.observe(sentinel);
        observerAttached = true;
      }
    });
  }
  sentinelWasVisible = nowVisible;
};

onMounted(() => {
  init();
  window.addEventListener('resize', handleResize);
  if (isMobile.value) window.addEventListener('scroll', onScroll);
  createObserver();
  observerAttached = false;
  sentinelWasVisible = isSentinelVisible();
});
onUnmounted(() => {
  observer?.disconnect();
  observerAttached = false;
  sentinelWasVisible = false;
  window.removeEventListener('resize', handleResize);
  window.removeEventListener('scroll', onScroll);
});

const scrollToTop = () => window.scrollTo({ top: 0, behavior: 'smooth' });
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
