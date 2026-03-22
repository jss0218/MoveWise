import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function searchAddress(address) {
  const { data } = await api.post("/api/search", { address });
  return data;
}

export async function getAddressSuggestions(query) {
  const { data } = await api.get("/api/suggest", {
    params: { q: query },
  });
  return data.suggestions || [];
}

export async function askFollowup(message, context) {
  const { data } = await api.post("/api/chat", { message, context });
  return data;
}
