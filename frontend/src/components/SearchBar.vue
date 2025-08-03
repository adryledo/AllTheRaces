<template>
  <div class="mb-4">
    <input :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value); $emit('input', $event.target.value)"
      @keyup.enter="$emit('search')" type="text" class="form-control mb-1" :placeholder="computedPlaceholder" />

    <SearchFilters
      :disableFilters="disableFilters"
      :selectedRegions="selectedRegions"
      :selectedSports="selectedSports"
      @update:selectedRegions="$emit('update:selectedRegions', $event)"
      @update:selectedSports="$emit('update:selectedSports', $event)"
      @input="$emit('input')"
    />

    <div class="d-flex gap-2 mt-3">
      <button class="btn button-primary" @click="$emit('search')">{{$t('search.search')}}</button>
      <button class="btn button-primary" @click="$emit('clear')">{{$t('search.clear')}}</button>
    </div>
  </div>
</template>

<script>

import SearchFilters from './SearchFilters.vue';

export default {
  name: 'SearchBar',
  components: {
    SearchFilters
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
