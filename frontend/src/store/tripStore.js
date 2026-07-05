import { create } from "zustand";

export const useTripStore = create((set) => ({
  currentTrip: null,
  chatLog: [],
  loading: false,
  error: null,

  setCurrentTrip: (trip) => set({ currentTrip: trip }),
  setChatLog: (log) => set({ chatLog: log }),
  appendChat: (msg) => set((s) => ({ chatLog: [...s.chatLog, msg] })),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
}));
