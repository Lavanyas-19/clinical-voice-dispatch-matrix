'use client';

import React from 'react';
import { Provider } from 'react-redux';
import { store } from '../redux/store';
import './globals.css';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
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