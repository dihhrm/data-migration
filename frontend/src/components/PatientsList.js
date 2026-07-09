import { ref, onMounted } from "vue";
import patient_service from "../services/patient_service";
import observation_service from "../services/observation_service";

const PatientsList = {
  setup() {
    const patients = ref([]);
    const selectedPatientId = ref(null);
    const observationsByPatient = ref({});
    const loadingPatientId = ref(null);

    onMounted(async () => {
      patients.value = await patient_service.getPatients();
    });

    const selectedPatient = async (patient) => {
      if (selectedPatientId.value === patient.id) {
        selectedPatientId.value = null;
        return;
      }

      selectedPatientId.value = patient.id;

      if (observationsByPatient.value[patient.id]) {
        return;
      }

      loadingPatientId.value = patient.id;
      const observations = await observation_service.getObservations();
      observationsByPatient.value[patient.id] = observations.filter(
        (o) => o.patient === patient.id
      );

      if (loadingPatientId.value === patient.id) {
        loadingPatientId.value = null;
      }
    };

    return {
      patients,
      selectedPatientId,
      observationsByPatient,
      loadingPatientId,
      selectedPatient,
    };
  },
};

export default PatientsList;
