<template v-if="!disableFilters">
  <MultiSelect
    :options="regionSearchResults"
    :modelValue="selectedRegions"
    @update:modelValue="val => {
      $emit('update:selectedRegions', val)
      $emit('input');
    }"
    @search-change="searchRegionOptions"
    :internal-search="false"
    label="name"
    track-by="regionId"
    placeholder="Filter by region"
    :hide-selected="true"
    clearable
    multiple
  />

  <MultiSelect
    :options="sportSearchResults"
    :modelValue="selectedSports"
    @update:modelValue="val => {
      $emit('update:selectedSports', val)
      $emit('input');
    }"
    @search-change="searchSportOptions"
    :internal-search="false"
    label="name"
    track-by="sportId"
    placeholder="Filter by sport"
    :hide-selected="true"
    clearable
    multiple
  />
</template>

<script setup lang="ts">
  import MultiSelect from 'vue-multiselect';
  import { regionOptions } from '../data/regionOptions';
  import { sportOptions } from '../data/sportOptions';
  import { ref, computed } from 'vue';
  import 'vue-multiselect/dist/vue-multiselect.css';

  const props = defineProps<{
    disableFilters: boolean;
    selectedRegions: unknown[];
    selectedSports: unknown[];
  }>();

  const emit = defineEmits([
    'update:selectedRegions',
    'update:selectedSports',
    'input'
  ]);

  const selectedCountry = ref('ES');
  const removeAccents = (str: string) => {
    return str.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  };

  const filteredRegionOptions = computed(() =>
    Array.isArray(regionOptions[selectedCountry.value])
      ? regionOptions[selectedCountry.value]
      : []
  );
  const filteredSportOptions = computed(() =>
    Array.isArray(sportOptions) ? sportOptions : []
  );

  function searchOptions(options: any[], search: string) {
    if (!search) return options;
    const normalizedSearch = removeAccents(search).toLowerCase();
    return options.filter(option => {
      const normalizedOption = removeAccents(option.name).toLowerCase();
      return normalizedOption.includes(normalizedSearch);
    });
  }

  const regionSearchResults = ref(filteredRegionOptions.value);
  const searchRegionOptions = (search: string) => {
    regionSearchResults.value = searchOptions(filteredRegionOptions.value, search);
  };

  const sportSearchResults = ref(filteredSportOptions.value);
  const searchSportOptions = (search: string) => {
    sportSearchResults.value = searchOptions(filteredSportOptions.value, search);
  };
</script>
