import { api } from "./api";

// Get all patients from Migrated Data
const getPatients = (params = {}) => api.get("/patients", { params });

export default { getPatients };
