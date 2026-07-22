'use client';

import React, { useEffect } from 'react';
import { Provider } from 'react-redux';
import { store } from '../redux/store';
import './globals.css';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/encounters")
      .then((res) => res.json())
      .then((data) => {
        if (data.success && data.encounters) {
          console.log("Permanently restoring database ledger to window session...");
          window.sessionStorage.setItem("pastEncounters", JSON.stringify(data.encounters));
          window.sessionStorage.setItem("encounters", JSON.stringify(data.encounters));
        }
      })
      .catch((err) => console.error("Database initialization fetch failed:", err));
  }, []);
  return (
    <html lang="en" className="h-full bg-slate-950 text-slate-100">
      <body className="h-full antialiased font-sans">
        {/* Injecting the central Redux global pipeline layer mapping */}
        <Provider store={store}>
          {children}
        </Provider>
      </body>
    </html>
  );
}