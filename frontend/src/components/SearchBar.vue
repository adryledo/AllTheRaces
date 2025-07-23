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
        :options="filteredRegionOptions"
        :modelValue="selectedRegions"
        @update:modelValue="val => {
          $emit('update:selectedRegions', val)
          $emit('input');
        }"
        label="name"
        track-by="regionId"
        placeholder="Filter by region"
        :filter="ignoreCaseAndAccentsFilter"
        clearable
        multiple
        searchable
      />

      <MultiSelect
        :options="sportOptions"
        :modelValue="selectedSports"
        @update:modelValue="val => {
          $emit('update:selectedSports', val)
          $emit('input');
        }"
        label="name"
        track-by="sportId"
        placeholder="Filter by sport"
        :filter="ignoreCaseAndAccentsFilter"
        clearable
        multiple
        searchable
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

    // ✅ ALWAYS return an array — fallback to [] if undefined
    const filteredRegionOptions = computed(() =>
      Array.isArray(regionOptions[selectedCountry.value])
        ? regionOptions[selectedCountry.value]
        : []
    );

    const validSportOptions = computed(() =>
      Array.isArray(sportOptions) ? sportOptions : []
    );

    // TODO: THIS IS NOT BEING TRIGGERED
    const ignoreCaseAndAccentsFilter = (option, search) => {
      if (!search) return true;
      const normalizedOption = removeAccents(option.name);
      const normalizedSearch = removeAccents(search);
      return normalizedOption.toLowerCase().includes(normalizedSearch.toLowerCase());
    };

    return {
      selectedCountry,
      filteredRegionOptions,
      sportOptions: validSportOptions,
      ignoreCaseAndAccentsFilter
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
