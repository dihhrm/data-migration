import { api } from "./api";

// Get all patients from Migrated Data
const getObservations = (params = {}) => api.get("/observations", { params });

export default { getObservations };
