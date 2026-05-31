import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
// Test path alias import
import { testUtility } from "@utils/test";

// Verify path alias works
console.log(testUtility());

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
