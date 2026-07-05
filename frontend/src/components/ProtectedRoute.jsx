import { Navigate } from "react-router-dom";
import { AuthAPI } from "../api/client";

export default function ProtectedRoute({ children }) {
  if (!AuthAPI.isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return children;
}
