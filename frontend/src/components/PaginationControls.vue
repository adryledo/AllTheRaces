<template>
    <div class="d-flex justify-content-center my-4">
        <nav aria-label="Pagination">
            <ul class="pagination">
            <li
                class="page-item"
                :class="{ disabled: currentPage === 1 }"
            >
                <button class="page-link" @click="$emit('previous')">&#171;</button>
            </li>
            <li
                v-for="page in totalPages"
                :key="page"
                class="page-item"
                :class="{ active: currentPage === page }"
            >
                <button class="page-link" @click="$emit('goto', page)">{{ page }}</button>
            </li>
            <li
                class="page-item"
                :class="{ disabled: serverPage === totalServerPages && currentPage === totalPages }"
            >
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
  emits: ['previous', 'next', 'goto']
};
</script>
