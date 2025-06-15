<template>
  <div class="gallery-hero">
    <div class="gallery-hero-content">
      <h1 class="gallery-title">{{ title }}</h1>
      <SearchBar
        v-model="searchQuery"
        :placeholder="searchPlaceholder"
        @search="searchItems"
        @clear="clearSearchBar"
        @input="filterAndPaginate"
        class="gallery-searchbar"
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

<script>
import SearchBar from './SearchBar.vue';
import PaginationControls from './PaginationControls.vue';
import { ref, computed, onMounted } from 'vue';

export default {
  name: 'GalleryPage',
  components: { SearchBar, PaginationControls },
  props: {
    title: { type: String, required: true },
    searchPlaceholder: { type: String, default: 'Search...' },
    fetchPage: { type: Function, required: true },
    searchApi: { type: Function, required: true },
    itemsPerPage: { type: Number, default: 9 }
  },
  setup(props) {
    const allItems = ref([]);
    const filteredItems = ref([]);
    const searchQuery = ref('');
    const currentPage = ref(1);
    const serverPage = ref(1);
    const totalServerPages = ref(1);

    const paginatedItems = computed(() => {
      if (!filteredItems.value) return [];
      return filteredItems.value.slice(
        (currentPage.value - 1) * props.itemsPerPage,
        currentPage.value * props.itemsPerPage
      );
    });

    const totalPages = computed(() => {
      if (!filteredItems.value) return 0;
      return Math.ceil(filteredItems.value.length / props.itemsPerPage);
    });

    const goToPage = (page) => {
      currentPage.value = page;
    };

    const goToPreviousPage = () => {
      if (currentPage.value > 1) currentPage.value--;
    };

    const goToNextPage = async () => {
      if (currentPage.value >= totalPages.value && serverPage.value < totalServerPages.value) {
        const newData = await props.fetchPage(serverPage.value + 1);
        if (newData.items && newData.items.length > 0) {
          serverPage.value++;
          allItems.value = allItems.value.concat(newData.items);
          totalServerPages.value = newData.totalPages;
          resetFilter();
        }
      }
      if (currentPage.value < totalPages.value) {
        goToPage(currentPage.value + 1);
      }
    };

    const searchItems = async () => {
      try {
        const items = await props.searchApi(searchQuery.value);
        filteredItems.value = items;
        goToPage(1);
      } catch (error) {
        console.error('Error searching items:', error);
      }
    };

    const clearSearchBar = () => {
      resetFilter();
      goToPage(1);
    };

    const resetFilter = () => {
      searchQuery.value = '';
      filteredItems.value = [...allItems.value];
    };

    const filterAndPaginate = () => {
      const lowerCaseFilter = searchQuery.value.toLowerCase();
      if (lowerCaseFilter.length >= 3) {
        filteredItems.value = allItems.value.filter(item =>
          item.title
            .toLowerCase()
            .normalize('NFD')
            .replace(/\u0300-\u036f/g, '')
            .includes(
              lowerCaseFilter
                .normalize('NFD')
                .replace(/\u0300-\u036f/g, '')
            )
        );
      } else {
        filteredItems.value = [...allItems.value];
        return;
      }
      goToPage(1);
    };

    const init = async () => {
      const initialData = await props.fetchPage(1);
      allItems.value = initialData.items;
      filteredItems.value = [...allItems.value];
      totalServerPages.value = initialData.totalPages;
    };

    onMounted(init);

    return {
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
      totalServerPages
    };
  }
};
</script>
