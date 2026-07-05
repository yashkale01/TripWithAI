import axios from "axios";

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api",
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

client.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err?.response?.status === 401) {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("username");
      if (window.location.pathname !== "/login") {
        window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  }
);

export const TripsAPI = {
  list: () => client.get("/trips/"),
  create: (payload) =>{
    console.log("Creating trip with payload:", payload); // Debugging line
    return client.post("/trips/", payload)},
  get: (id) => client.get(`/trips/${id}/`),
  generatePlan: (id) => client.post(`/trips/${id}/generate_plan/`),
  chat: (id, message) => client.post(`/trips/${id}/chat/`, { message }),
  chatHistory: (id) => client.get(`/trips/${id}/chat_history/`),
  visionAnalyze: (payload) => client.post("/trips/vision_analyze/", payload),
};

export const AuthAPI = {
  login: (username, password) =>
    client.post("/auth/login/", { username, password }).then((res) => {
      localStorage.setItem("access_token", res.data.access);
      localStorage.setItem("refresh_token", res.data.refresh);
      localStorage.setItem("username", username);
      return res.data;
    }),

  register: (payload) =>
    client.post("/auth/register/", payload).then((res) => {
      localStorage.setItem("access_token", res.data.access);
      localStorage.setItem("refresh_token", res.data.refresh);
      localStorage.setItem("username", res.data.username);
      return res.data;
    }),

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("username");
  },

  isAuthenticated: () => !!localStorage.getItem("access_token"),

  currentUsername: () => localStorage.getItem("username"),
};

export default client;
