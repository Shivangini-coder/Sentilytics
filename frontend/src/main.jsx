// main.jsx
//
// PURPOSE
// -------
// The actual entry point Vite/index.html boots: mounts <App /> into
// the #root div and pulls in our global stylesheet. Kept deliberately
// tiny — all real structure lives in App.jsx.

import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App.jsx";
import { AuthProvider } from "./context/AuthContext.jsx";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      {/* AuthProvider wraps the whole app so any component can read
          "who is logged in?" via useAuth() without prop-drilling a
          user object down through every page and component. */}
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>
);
