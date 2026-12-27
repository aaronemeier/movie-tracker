import {defineRouting} from 'next-intl/routing';

export const routing = defineRouting({
  locales: ['en', 'de'],
  defaultLocale: 'en',
  pathnames: {
    '/': '/',
    '/reset-password': {
      de: '/passwort-zuruecksetzen',
    },
    '/activate-account': {
      de: '/konto-aktivieren',
    },
    '/resend-activation': {
      de: '/aktivierung-erneut-senden',
    },
    '/sign-up': {
      de: '/registrieren',
    },
    '/login': {
      de: '/anmelden',
    },
    '/settings': {
      de: '/einstellungen',
    },
    '/settings/profile': {
      de: '/einstellungen/profil',
    },
    '/settings/password': {
      de: '/einstellungen/passwort',
    },
    '/settings/email': {
      de: '/einstellungen/email',
    },
    '/settings/plex': {
      de: '/einstellungen/plex',
    },
    '/discover': {
      de: '/entdecken',
    },
    '/watchlist': {
      de: '/merkliste',
    },
    '/title/[id]': {
      de: '/titel/[id]',
    },
    '/search': {
      de: '/suche',
    },
  },
});
