'use client';

import React from 'react';
import ToasterProvider from '@/context/ToasterContext';
import Toaster from '@/components/Toaster';

export default function Layout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <>
      <ToasterProvider>
        <Toaster />
        {children}
      </ToasterProvider>
    </>
  );
}
