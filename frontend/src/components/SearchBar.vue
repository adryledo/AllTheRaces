<template>
  <div class="mb-4">
    <input
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value); $emit('input', $event.target.value)"
      @keyup.enter="$emit('search')"
      type="text"
      class="form-control"
      :placeholder="computedPlaceholder"
    />
    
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
    
    <div class="d-flex gap-2 mt-3">
      <button class="btn button-primary" @click="$emit('search')">{{$t('search.search')}}</button>
      <button class="btn button-primary" @click="$emit('clear')">{{$t('search.clear')}}</button>
    </div>
  </div>
</template>

<script>
import MultiSelect from 'vue-multiselect';
import { regionOptions } from '../data/regionOptions';
import { sportOptions } from '../data/sportOptions';
import { ref, computed } from 'vue';
import 'vue-multiselect/dist/vue-multiselect.css';

export default {
  name: 'SearchBar',
  components: {
    MultiSelect
  },
  props: {
    modelValue: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    selectedRegions: {
      type: Array,
      default: () => []
    },
    selectedSports: {
      type: Array,
      default: () => []
    },
    disableFilters: {
      type: Boolean,
      default: false
    }
  },
  setup() {
    const selectedCountry = ref('ES');
    const removeAccents = (str) => {
      return str.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    };

    // Always return an array — fallback to [] if undefined
    const filteredRegionOptions = computed(() =>
      Array.isArray(regionOptions[selectedCountry.value])
        ? regionOptions[selectedCountry.value]
        : []
    );
    const filteredSportOptions = computed(() =>
      Array.isArray(sportOptions) ? sportOptions : []
    );

    // Generic search function for options
    function searchOptions(options, search) {
      if (!search) return options;
      const normalizedSearch = removeAccents(search).toLowerCase();
      return options.filter(option => {
        const normalizedOption = removeAccents(option.name).toLowerCase();
        return normalizedOption.includes(normalizedSearch);
      });
    }

    // Region search state and handler
    const regionSearchResults = ref(filteredRegionOptions.value);
    const searchRegionOptions = (search) => {
      regionSearchResults.value = searchOptions(filteredRegionOptions.value, search);
    };

    // Sport search state and handler
    const sportSearchResults = ref(filteredSportOptions.value);
    const searchSportOptions = (search) => {
      sportSearchResults.value = searchOptions(filteredSportOptions.value, search);
    };

    return {
      selectedCountry,
      regionSearchResults,
      sportSearchResults,
      searchRegionOptions,
      searchSportOptions
    };
  },
  computed: {
    computedPlaceholder() {
      return this.placeholder || this.$t('search.placeholder');
    }
  },
  emits: [
    'update:modelValue',
    'update:selectedRegions',
    'update:selectedSports',
    'search',
    'clear',
    'input'
  ]
};
</script>
