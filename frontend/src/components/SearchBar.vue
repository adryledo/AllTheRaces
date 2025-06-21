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
    <div class="d-flex gap-2 mt-3">
      <button class="btn button-primary" @click="$emit('search')">{{$t('search.search')}}</button>
      <button class="btn button-primary" @click="$emit('clear')">{{$t('search.clear')}}</button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SearchBar',
  props: {
    modelValue: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    }
  },
  computed: {
    computedPlaceholder() {
      return this.placeholder || this.$t('search.placeholder');
    }
  },
  emits: ['update:modelValue', 'search', 'clear', 'input']
};
</script>
