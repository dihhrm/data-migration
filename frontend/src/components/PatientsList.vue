<script lang="js" src="./PatientsList.js" />

<template>
  <ul class="patients-list">
    <li
      v-for="patient in patients"
      :key="patient.id"
      class="patients-list__item"
      :class="{ 'patients-list__item--selected': selectedPatientId === patient.id }"
      @click="selectedPatient(patient)"
    >
      <span class="patients-list__name">{{ patient.first_name }} {{ patient.surname }}</span>

      <div v-if="selectedPatientId === patient.id" class="patients-list__observations">
        <p v-if="loadingPatientId === patient.id" class="patients-list__loading">
          Loading observations..
        </p>
        <ul v-else-if="observationsByPatient[patient.id]?.length">
          <li
            v-for="obs in observationsByPatient[patient.id]"
            :key="obs.id"
            class="patients-list__observation"
          >
            {{ obs.category }} — {{ obs.status }}
          </li>
        </ul>
        <p v-else class="patients-list__empty">No observations found</p>
      </div>
    </li>
  </ul>
</template>

<style>
.patients-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.patients-list__item {
  padding: 0.5rem;
  border-bottom: 1px solid #ddd;
  cursor: pointer;
}

.patients-list__item--selected {
  background: #f5f5f5;
}

.patients-list__name {
  font-weight: 600;
}

.patients-list__observations {
  margin: 0.5rem 0 0 1rem;
}

.patients-list__observation {
  color: #333;
}

.patients-list__loading,
.patients-list__empty {
  color: #666;
  font-style: italic;
}
</style>
