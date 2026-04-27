<template>
  <RouterView />
  <div v-if="isMock" class="mock-indicator">[Mock]</div>
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router'
const isMock = import.meta.env.VITE_USE_MOCK === 'true'
</script>
