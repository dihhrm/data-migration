<script setup>
import PatientsList from "./components/PatientsList.vue";
</script>

<template>
  <div class="app">
    <header class="app__header">
      <h1 class="app__title">Clinical Migration Console</h1>
    </header>
    <main class="app__main">
      <div>
        <h4>Patients migrated</h4>
        <PatientsList />
      </div>
    </main>
  </div>
</template>
