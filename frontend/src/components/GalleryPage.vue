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
    
    <PaginationControls
      :currentPage="currentPage"
      :totalPages="totalPages"
      :serverPage="serverPage"
      :totalServerPages="totalServerPages"
      @previous="goToPreviousPage"
      @next="goToNextPage"
      @goto="goToPage"
      class="gallery-pagination"
    />
  </div>
</template>

<script setup>
import SearchBar from './SearchBar.vue';
import PaginationControls from './PaginationControls.vue';
import usePaginatedSearch from '../utils/usePaginatedSearch';
import { ref, onMounted } from 'vue';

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

onMounted(init);
</script>
