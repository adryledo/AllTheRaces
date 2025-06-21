import { ref, computed } from 'vue';

/**
 * Generic composable for paginated search and filtering.
 * @param {Object} options
 * @param {Function} options.fetchPage - async (page) => { items, totalPages }
 * @param {Function} options.searchApi - async (query) => items
 * @param {number} options.itemsPerPage
 * @param {string} options.queryKey - key for v-model (e.g. 'searchQuery')
 * @returns {Object}
 */
type ItemWithTitle = { title: string; [key: string]: any };

export default function usePaginatedSearch({ fetchPage, searchApi, itemsPerPage = 9 }) {
  const allItems = ref<ItemWithTitle[]>([]);
  const filteredItems = ref<ItemWithTitle[]>([]);
  const searchQuery = ref('');
  const currentPage = ref(1);
  const serverPage = ref(1);
  const totalServerPages = ref(1);

  const paginatedItems = computed(() => {
    if (!filteredItems.value) return [];
    return filteredItems.value.slice(
      (currentPage.value - 1) * itemsPerPage,
      currentPage.value * itemsPerPage
    );
  });

  const totalPages = computed(() => {
    if (!filteredItems.value) return 0;
    return Math.ceil(filteredItems.value.length / itemsPerPage);
  });

  const goToPage = (page) => {
    currentPage.value = page;
  };

  const goToPreviousPage = () => {
    if (currentPage.value > 1) currentPage.value--;
  };

  const goToNextPage = async () => {
    if (currentPage.value >= totalPages.value && serverPage.value < totalServerPages.value) {
      const newData = await fetchPage(serverPage.value + 1);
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
      const items = await searchApi(searchQuery.value);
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

  // Initial fetch
  const init = async () => {
    const initialData = await fetchPage(1);
    allItems.value = initialData.items;
    filteredItems.value = [...allItems.value];
    totalServerPages.value = initialData.totalPages;
  };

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
    init,
    totalServerPages
  };
}

// This composable is now superseded by GalleryPage.vue for gallery/search/pagination UI.
// You may keep this if you want to reuse the logic elsewhere, or remove it if not needed.
