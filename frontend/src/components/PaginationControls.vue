<template>
  <div class="d-flex justify-content-center my-4 d-none d-md-flex">
    <nav aria-label="Pagination">
      <ul class="pagination">
        <li class="page-item" :class="{ disabled: currentPage === 1 }">
          <button class="page-link" @click="$emit('previous')">&#171;</button>
        </li>
        <template v-for="page in paginationRange" :key="page">
          <li v-if="page === '...'" class="page-item disabled">
            <span class="page-link">...</span>
          </li>
          <li v-else class="page-item" :class="{ active: currentPage === page }">
            <button class="page-link" @click="$emit('goto', page)">{{ page }}</button>
          </li>
        </template>
        <li class="page-item" :class="{ disabled: serverPage === totalServerPages && currentPage === totalPages }">
          <button class="page-link" @click="$emit('next')">&#187;</button>
        </li>
      </ul>
    </nav>
  </div>
</template>

<script>
export default {
  name: 'PaginationControls',
  props: {
    currentPage: {
      type: Number,
      required: true
    },
    totalPages: {
      type: Number,
      required: true
    },
    serverPage: {
      type: Number,
      required: true
    },
    totalServerPages: {
      type: Number,
      required: true
    }
  },
  emits: ['previous', 'next', 'goto'],
  computed: {
    paginationRange() {
      const total = this.totalPages;
      const current = this.currentPage;
      if (total <= 7) {
        return Array.from({ length: total }, (_, i) => i + 1);
      }
      const range = [];
      range.push(1);
      if (current > 4) range.push('...');
      for (let i = Math.max(2, current - 1); i <= Math.min(total - 1, current + 1); i++) {
        range.push(i);
      }
      if (current < total - 3) range.push('...');
      range.push(total);
      return range;
    }
  }
};
</script>
