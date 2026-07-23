import axios from 'axios'

export const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api'

const api = axios.create({ baseURL: API_BASE })

export default api
