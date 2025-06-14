<template>
  <div class="mb-4">
    <input
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value); $emit('input', $event.target.value)"
      @keyup.enter="$emit('search')"
      type="text"
      class="form-control"
      :placeholder="placeholder || 'Search...'"
    />
    <button class="btn btn-primary mt-2 me-2" @click="$emit('search')">Search</button>
    <button class="btn btn-primary mt-2" @click="$emit('clear')">Clear</button>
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
      default: 'Search...'
    }
  },
  emits: ['update:modelValue', 'search', 'clear', 'input']
};
</script>
