import client from "./client";

export const uploadReceipt = (file) => {
  const form = new FormData();
  form.append("file", file);
  return client.post("/api/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const fetchExpenses = (params = {}) =>
  client.get("/api/expenses", { params });

export const deleteExpense = (id) =>
  client.delete(`/api/expenses/${id}`);

export const updateExpense = (id, data) =>
  client.put(`/api/expenses/${id}`, data);

export const fetchSummary = (month) =>
  client.get("/api/summary", { params: month ? { month } : {} });
