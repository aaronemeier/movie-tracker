const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
const DEBUG_MODE_ENABLED = process.env.NEXT_PUBLIC_DEBUG_MODE_ENABLED === 'true';
const DEMO_USER_EMAIL = process.env.NEXT_PUBLIC_DEMO_USER_EMAIL;
const DEMO_USER_PASSWORD = process.env.NEXT_PUBLIC_DEMO_USER_PASSWORD || '';
const MAINTENANCE_MODE = process.env.NEXT_PUBLIC_MAINTENANCE_MODE === 'true';

const settings = {
  BACKEND_URL,
  DEBUG_MODE_ENABLED,
  DEMO_USER_EMAIL,
  DEMO_USER_PASSWORD,
  MAINTENANCE_MODE,
};
console.info('Settings loaded: ', settings);
export {settings};

export const Constants = {
  REPOSITORY_URL: 'https://github.com/aaronemeier/movie-tracker',
  REDIRECT_TIMEOUT_SECONDS: 5,
  MAINTENANCE_RETRY_INTERVAL_IN_SECONDS: 7,
  DEFAULT_PAGINATION_SIZE: 20,
  UNKNOWN_COVER: '/cover.png',
};

export const ValidationRules = {
  PASSWORD_MIN_LENGTH: 8,
  PASSWORD_MAX_LENGTH: 128,
};
