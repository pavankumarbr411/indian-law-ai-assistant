import axios from "axios";

const BASE_URL = "http://127.0.0.1:8000";

// Axios instance for authenticated calls
const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

// Attach token automatically
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

// ========================
// Auth APIs
// ========================
export const registerUser = async (userData) => {
  try {
    const response = await apiClient.post("/auth/register", userData);
    return response.data;
  } catch (error) {
    console.error("Register Error:", error.response?.data || error.message);
    throw error;
  }
};

export const loginUser = async (credentials) => {
  try {
    const response = await apiClient.post("/auth/login", credentials);

    const { access_token, username, email } = response.data;

    if (!access_token) throw new Error("Invalid login response: No token received");

    // Save to localStorage
    localStorage.setItem("token", access_token);
    if (username) localStorage.setItem("username", username);
    if (email) localStorage.setItem("email", email);

    return response.data;
  } catch (error) {
    console.error("Login Error:", error.response?.data || error.message);
    throw error;
  }
};


// ========================
// Other APIs (unchanged)
// ========================
export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await apiClient.post("/upload/", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  } catch (error) {
    console.error("Upload Error:", error.response?.data || error.message);
    throw error;
  }
};

export const generateBailDoc = async (details) => {
  try {
    const response = await apiClient.post("/documents/bail", details);
    return response.data;
  } catch (error) {
    console.error("Document Generation Error:", error.response?.data || error.message);
    throw error;
  }
};

export const sendChatQuery = async (question) => {
  try {
    const response = await apiClient.post("/chat/", { question });
    return response.data;
  } catch (error) {
    console.error("Chat Error:", error.response?.data || error.message);
    throw error;
  }
};

export const getCaseHistory = async () => {
  try {
    const response = await apiClient.get("/cases/history");
    return response.data;
  } catch (error) {
    console.error("Case History Error:", error.response?.data || error.message);
    throw error;
  }
};
