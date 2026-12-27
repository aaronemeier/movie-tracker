import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

/** @type {import('next').NextConfig} */
const nextConfig: NextConfig = {
  poweredByHeader: false,
  images: {
    remotePatterns: [
      new URL('https://m.media-amazon.com/images/**')
    ],
  },
  compiler: {
    removeConsole: process.env.NODE_ENV === 'production',
  },
  sassOptions: {
    silenceDeprecations: [
        // Should've been fixed with Next.js 15.1, but still occurs https://github.com/vercel/next.js/issues/71638
        'legacy-js-api', // https://sass-lang.com/documentation/breaking-changes/legacy-js-api/#silencing-warnings
        //  Unfortunately, we need Bootstrap v6 in order to migrate to @use and fix the color functions deprecations
        'import', // https://sass-lang.com/documentation/breaking-changes/import/
        "color-functions", // https://sass-lang.com/documentation/breaking-changes/color-functions/
    ],
    quietDeps: true, // Needed to suppress import deprecation warnings
  }
};
const withNextIntl = createNextIntlPlugin();
export default withNextIntl(nextConfig);
