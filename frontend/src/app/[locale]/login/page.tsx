'use client';

import {Link} from '@/i18n/navigation';
import Loader from '@/components/Loader';
import {z} from 'zod';
import {settings} from '@/config';
import {useForm} from 'react-hook-form';
import {AxiosError} from 'axios';
import clsx from 'clsx';
import {useAuth} from '@/hooks/useAuth';
import {useTranslations} from 'next-intl';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';

const loginSchema = z.object({
  email: z.email('Invalid email address'),
  password: z.string().min(3, 'Password must be at least 3 characters long'),
});

type LoginSchema = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const getInitialValues = () => {
    if (settings.DEBUG_MODE_ENABLED && settings.DEMO_USER_EMAIL) {
      return {
        email: settings.DEMO_USER_EMAIL,
        password: settings.DEMO_USER_PASSWORD,
      };
    }
    return {
      email: '',
      password: '',
    };
  };
  const {
    register,
    handleSubmit,
    setError,
    formState: {errors, isSubmitting},
  } = useForm<LoginSchema>({
    resolver: standardSchemaResolver(loginSchema),
    defaultValues: getInitialValues(),
  });
  const {login} = useAuth();
  const t = useTranslations('LoginPage');

  const onSubmit = async (data: LoginSchema) => {
    try {
      await login(data.email, data.password);
    } catch (error) {
      if (error instanceof AxiosError && error.response?.status === 401) {
        setError('email', {message: t('invalidCredentials')});
      } else {
        setError('email', {message: t('unknownError')});
      }
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      <main>
        <section className="container">
          <div className="row justify-content-center">
            <div className="col-xl-4 col-lg-5 col-md-7 col-sm-10">
              <div className="card border-0 ">
                <div className="card-body p-0">
                  <form onSubmit={handleSubmit(onSubmit)} className="p-4 p-md-5 rounded-3 bg-p border-0">
                    <div className="row g-3">
                      <div className="col">
                        <div className="form-floating has-validation m-1">
                          <input
                            data-testid="login-email"
                            autoFocus={true}
                            autoComplete="username"
                            {...register('email')}
                            className={clsx(['form-control form-floating border-0'], errors.email ? ' is-invalid' : '')}
                            placeholder={t('placeHolderEmail')}
                            required
                          />
                          <label className="form-label" htmlFor="email">
                            {t('labelEmail')}
                          </label>
                          {errors.email && <div className="invalid-feedback">{errors.email.message}</div>}
                        </div>
                      </div>
                    </div>
                    <div className="row g-3">
                      <div className="col">
                        <div className="form-floating has-validation m-1">
                          <input
                            data-testid="login-password"
                            autoComplete="current-password"
                            className={clsx(
                              ['form-control form-floating border-0'],
                              errors.password ? ' is-invalid' : ''
                            )}
                            {...register('password')}
                            placeholder={t('placeHolderPassword')}
                            type="password"
                          />
                          <label htmlFor="password">{t('labelPassword')}</label>
                          <div className="invalid-feedback">
                            {errors.password && <div className="invalid-feedback">{errors.password.message}</div>}
                          </div>
                        </div>
                      </div>
                      <p className="m-1 float-end">
                        <Link href="/reset-password" className="text-muted">
                          {t('forgotPassword')}
                        </Link>
                      </p>
                    </div>
                    <Loader isLoading={isSubmitting} />
                    <div className="row g-3 mt-1">
                      <div className="col g-3">
                        <button className="w-100 btn btn-md btn-warning" type="submit">
                          {t('loginButton')}
                        </button>
                      </div>
                    </div>
                    <hr />
                    {t.rich('noAccount', {
                      link: children => (
                        <Link className="text-muted" href="/sign-up">
                          {children}
                        </Link>
                      ),
                    })}
                  </form>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </>
  );
}
