import { Ref, ref, computed } from 'vue';

/**
 * Generic composable for paginated search and filtering.
 * @param {Object} options
 * @param {Function} options.fetchPage - async (page) => { items, totalPages }
 * @param {Function} options.searchApi - async (query) => items
 * @param {number} options.itemsPerPage
 * @param {string} options.queryKey - key for v-model (e.g. 'searchQuery')
 * @returns {Object}
 */
type Region = {
  regionId: string;
  name: string;
};
type Sport = {
  sportId: number;
  name: string;
};
type ItemWithTitle = {
  title: string;
  region?: Region;
  sport?: number;
  [key: string]: any;
};

export default function usePaginatedSearch(
  {
    fetchPage,
    searchApi,
    itemsPerPage = 9,
    selectedRegions,
    selectedSports
  }: {
    fetchPage: (page: number) => Promise<any>,
    searchApi: (query: string, regions: Region[], sports: Sport[]) => Promise<ItemWithTitle[]>,
    itemsPerPage?: number,
    selectedRegions: Ref<Region[]>,
    selectedSports: Ref<Sport[]>
  }
)
{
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

  // --- Mobile memory paging ---
  const currentMobilePages = ref(1);
  // Use filteredItems for mobile visibility so filters apply
  const visibleMobileItems = computed(() => {
    return filteredItems.value.slice(0, currentMobilePages.value * itemsPerPage);
  });
  const goToNextMobilePage = () => {
    // Determine max pages based on currently filtered items
    const maxPages = Math.ceil(filteredItems.value.length / itemsPerPage);
    // eslint-disable-next-line no-console
    console.log('[DEBUG] goToNextMobilePage: currentMobilePages', currentMobilePages.value, 'maxPages', maxPages);
    if (currentMobilePages.value < maxPages) {
      currentMobilePages.value++;
      // eslint-disable-next-line no-console
      console.log('[DEBUG] goToNextMobilePage: incremented to', currentMobilePages.value);
      return true;
    }
    // eslint-disable-next-line no-console
    console.log('[DEBUG] goToNextMobilePage: not incremented');
    return false;
  };
  const resetMobilePages = () => {
    currentMobilePages.value = 1;
  };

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
    // Desktop: classic paging
    console.debug('[PaginatedSearch] goToNextPage called. currentPage:', currentPage.value, 'totalPages:', totalPages.value, 'serverPage:', serverPage.value, 'totalServerPages:', totalServerPages.value);
    if (currentPage.value >= totalPages.value && serverPage.value < totalServerPages.value) {
      console.debug('[PaginatedSearch] Fetching next server page:', serverPage.value + 1);
      const newData = await fetchPage(serverPage.value + 1);
      console.debug('[PaginatedSearch] Fetched data:', newData);
      if (newData.items && newData.items.length > 0) {
        serverPage.value++;
        allItems.value = allItems.value.concat(newData.items);
        totalServerPages.value = newData.totalPages;
        console.debug('[PaginatedSearch] allItems after concat:', allItems.value.length);
        // Preserve current filters and update filtered items
        filterAndPaginate();
      } else {
        console.debug('[PaginatedSearch] No new items fetched.');
      }
    }
    if (currentPage.value < totalPages.value) {
      goToPage(currentPage.value + 1);
    }
  };

  const searchItems = async () => {
    try {
      const items = await searchApi(
        searchQuery.value,
        selectedRegions.value,
        selectedSports.value
      );
      // Add to allItems if they are not already present
      allItems.value = [...new Set([...allItems.value, ...items])];
      filteredItems.value = items;
      goToPage(1);
      resetMobilePages();
    } catch (error) {
      console.error('Error searching items:', error);
    }
  };

  const clearSearchBar = () => {
    resetFilter();
    goToPage(1);
    resetMobilePages();
  };

  const resetFilter = () => {
    searchQuery.value = '';
    selectedRegions.value = [];
    selectedSports.value = [];
    filteredItems.value = [...allItems.value];
  };

  // Move filterAndPaginate above goToNextPage so it can be called earlier
  const filterAndPaginate = () => {
    const lowerCaseFilter = searchQuery.value.toLowerCase();
    const hasRegionFilter = selectedRegions.value.length > 0;
    const hasSportFilter = selectedSports.value.length > 0;
    filteredItems.value = [...allItems.value];

    if (hasRegionFilter) {
      filteredItems.value = filteredItems.value.filter(item =>
        item.region?.regionId && selectedRegions.value.map(r => r.regionId).includes(item.region.regionId)
      );
    }

    if (hasSportFilter) {
      const selectedSportIds = selectedSports.value.map(s => s.sportId);
      filteredItems.value = filteredItems.value.filter(item => {
        if (item.sport == null) return false;
        if (Array.isArray(item.sport)) {
          return item.sport.some(sid => selectedSportIds.includes(sid));
        } else {
          return selectedSportIds.includes(item.sport);
        }
      });
    }

    if (lowerCaseFilter.length >= 3) {
      filteredItems.value = filteredItems.value.filter(item =>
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
    }
    
    goToPage(1);
    // Reset mobile pagination to start from first page after filter change
    currentMobilePages.value = 1;
  };

  // Initial fetch
  const init = async () => {
    const initialData = await fetchPage(1);
    allItems.value = initialData.items;
    filteredItems.value = [...allItems.value];
    totalServerPages.value = initialData.totalPages;
    // Ensure mobile pagination starts at first page
    currentMobilePages.value = 1;
  };

  return {
    searchQuery,
    selectedRegions,
    selectedSports,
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
    currentMobilePages, // ensure this is a ref
    visibleMobileItems,
    goToNextMobilePage
  };
}

// This composable is now superseded by GalleryPage.vue for gallery/search/pagination UI.
// You may keep this if you want to reuse the logic elsewhere, or remove it if not needed.
