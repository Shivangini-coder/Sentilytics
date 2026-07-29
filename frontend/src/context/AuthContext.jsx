// src/context/AuthContext.jsx
//
// PURPOSE
// -------
// Central place for "who is logged in, and what's their role?" state.
// Wraps the whole app (see main.jsx) so any component can call
// useAuth() to read the current user or trigger login/logout, instead
// of passing that state down through props on every page.
//
// WHY LOCALSTORAGE (not just React state)
// -------------------------------------------
// A JWT stored only in React state would vanish on every page
// refresh, logging the user out constantly. Persisting it in
// localStorage means a refreshed page can restore the session
// immediately (see the useEffect below) — the trade-off (XSS risk if
// the app had an injection vulnerability) is a reasonable one for
// this learning project; a production system might instead use an
// httpOnly cookie, which is worth mentioning if an interviewer asks
// about the security trade-off.

import { createContext, useContext, useEffect, useState } from "react";
import { loginRequest, registerRequest } from "../api/authApi";

const AuthContext = createContext(null);

const TOKEN_KEY = "sentilytics_token";
const ROLE_KEY = "sentilytics_role";
const EMAIL_KEY = "sentilytics_email";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [initializing, setInitializing] = useState(true);

  // On first mount, check whether a token already exists (from a
  // previous session) and restore the logged-in state from it, so a
  // page refresh doesn't silently log the user out.
  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY);
    const role = localStorage.getItem(ROLE_KEY);
    const email = localStorage.getItem(EMAIL_KEY);
    if (token && role) {
      setUser({ token, role, email });
    }
    setInitializing(false);
  }, []);

  function persistSession(token, role, email) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(ROLE_KEY, role);
    if (email) localStorage.setItem(EMAIL_KEY, email);
    setUser({ token, role, email });
  }

  async function login(email, password) {
    const response = await loginRequest(email, password);
    const { access_token, role } = response.data;
    persistSession(access_token, role, email);
    return role;
  }

  async function register(email, password) {
    const response = await registerRequest(email, password);
    const { access_token, role } = response.data;
    persistSession(access_token, role, email);
    return role;
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(ROLE_KEY);
    localStorage.removeItem(EMAIL_KEY);
    setUser(null);
  }

  const value = {
    user,
    isAuthenticated: Boolean(user),
    isAdmin: user?.role === "admin",
    initializing,
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// Custom hook so components do `const { user, login } = useAuth()`
// instead of importing useContext + AuthContext everywhere.
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
