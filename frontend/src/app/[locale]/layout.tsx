import {hasLocale, NextIntlClientProvider} from 'next-intl';
import {notFound} from 'next/navigation';
import {routing} from '@/i18n/routing';
import BootstrapClient from '@/components/BootstrapClient';

import type {Metadata, Viewport} from 'next';
import {Geist, Geist_Mono} from 'next/font/google';
import './globals.scss';
import Footer from '@/components/Footer';
import {NavBar} from '@/components/NavBar';
import React, {Suspense} from 'react';
import AuthProvider from '@/context/AuthContext';
import Loader from '@/components/Loader';
import {formats} from '@/i18n/formats';

const geistSans = Geist({
  variable: '--font-geist-sans',
  subsets: ['latin'],
});

const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  // Can't set the title here, otherwise we can't overwrite it in client components
  description: 'Track upcoming movies or tv shows',
  icons: {
    icon: '/favicon.ico',
  },
};

export const viewport: Viewport = {
  initialScale: 1,
  width: 'device-width',
  height: 'device-height',
  maximumScale: 1,
  minimumScale: 1,
};

export default async function LocaleLayout({
  children,
  params,
}: Readonly<{
  children: React.ReactNode;
  params: Promise<{locale: string}>;
}>) {
  const {locale} = await params;
  if (!hasLocale(routing.locales, locale)) {
    notFound();
  }

  return (
    <>
      <title>Movie Tracker</title>
      <html lang={locale}>
        <body className={`${geistSans.variable} ${geistMono.variable}`}>
          <NextIntlClientProvider formats={formats}>
            <Suspense fallback={<Loader isLoading={true} />}>
              <AuthProvider>
                <NavBar />
                <div>{children}</div>
                <Footer />
              </AuthProvider>
            </Suspense>
          </NextIntlClientProvider>
        </body>
        <BootstrapClient />
      </html>
    </>
  );
}
