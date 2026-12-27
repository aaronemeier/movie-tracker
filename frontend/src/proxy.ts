import type {NextRequest} from 'next/server';
import createMiddleware from 'next-intl/middleware';
import {routing} from '@/i18n/routing';
import {settings} from '@/config';

export const config = {
  matcher: '/((?!api|trpc|_next|_vercel|.*\\..*).*)',
};
const handleI18nRouting = createMiddleware(routing);

const protectedRoutes = ['/media', '/settings'];
const authRoutes = ['/login'];
const redirectTo = '/discover';

export function proxy(request: NextRequest) {
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const [, locale, ...segments] = request.nextUrl.pathname.split('/');
  const url = `/${segments.join('/')}`;

  if (settings.MAINTENANCE_MODE && !url.startsWith('maintenance')) {
    request.nextUrl.pathname = `/maintenance`;
  } else {
    const token = request.cookies.get('token')?.value;
    if (url === '/' && token) {
      request.nextUrl.pathname = redirectTo;
    }

    if (
      !token &&
      authRoutes.filter((route: string) => url.startsWith(route)).length == 0 &&
      protectedRoutes.filter((route: string) => url.startsWith(route)).length > 0
    ) {
      request.nextUrl.pathname = `/login`;
    }
  }

  return handleI18nRouting(request);
}
