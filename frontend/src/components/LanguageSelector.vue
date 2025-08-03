<template>
  <div class="language-selector dropdown" tabindex="0" @blur="closeDropdown">
    <button class="btn btn-light btn-sm dropdown-toggle d-flex align-items-center" type="button" @click="toggleDropdown">
      <span :class="['fi', currentFlag, 'me-2']"></span>
      {{ currentLabel }}
    </button>
    <ul class="dropdown-menu show" v-if="dropdownOpen">
      <li v-for="lang in languages" :key="lang.value">
        <a class="dropdown-item d-flex align-items-center" href="#" @click.prevent="selectLanguage(lang.value)">
          <span :class="['fi', lang.flag, 'me-2']"></span>
          {{ lang.label }}
        </a>
      </li>
    </ul>
  </div>
</template>

<script setup>
    import { ref, computed } from 'vue';
    import { useI18n } from 'vue-i18n';
    const { locale } = useI18n();

    const languages = [
        { value: 'en', label: 'EN', flag: 'fi-gb' },
        { value: 'es', label: 'ES', flag: 'fi-es' }
    ];

    const dropdownOpen = ref(false);

    const currentLang = computed(() => languages.find(l => l.value === locale.value) || languages[0]);
    const currentFlag = computed(() => currentLang.value.flag);
    const currentLabel = computed(() => currentLang.value.label);

    function toggleDropdown(event) {
        dropdownOpen.value = !dropdownOpen.value;
    }

    function closeDropdown() {
        dropdownOpen.value = false;
    }

    function selectLanguage(lang) {
        locale.value = lang;
        dropdownOpen.value = false;
    }
</script>

<style scoped>
    .language-selector {
      display: flex;
      justify-content: flex-end;
      width: 100%;
    }
    .dropdown-menu {
      display: block;
      position: absolute;
      top: calc(100% + 0.1rem); /* adds space between button and menu */
      right: 0;
      z-index: 1000;
      padding: 0.25rem 0;
      margin: 0;
      font-size: 1rem;
      color: #212529;
      background-color: #fff;
      border: 1px solid rgba(0,0,0,.15);
      border-radius: 0.25rem;
      box-shadow: 0 0.5rem 1rem rgba(0,0,0,.175);
    }
    .fi {
        margin-right: 4px;
    }
</style>
