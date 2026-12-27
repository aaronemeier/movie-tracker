'use client';

import React from 'react';
import {useTranslations} from 'next-intl';
import {useUser} from '@/hooks/useUser';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import {AxiosError} from 'axios';
import {UserCreate} from '@/models/UserCreate';
import clsx from 'clsx';
import {Link} from '@/i18n/navigation';
import Loader from '@/components/Loader';
import {ValidationRules} from '@/config';

export default function SignUpPage() {
  const t = useTranslations('SignUpPage');
  const {createUser} = useUser();
  const createUserSchema = z.object({
    email: z.email(t('invalidEmail')),
    password: z
      .string()
      .min(ValidationRules.PASSWORD_MIN_LENGTH, {
        error: t('passwordMinLength', {count: ValidationRules.PASSWORD_MIN_LENGTH}),
      })
      .max(ValidationRules.PASSWORD_MAX_LENGTH, {
        error: t('passwordMaxLength', {count: ValidationRules.PASSWORD_MAX_LENGTH}),
      }),
  });
  type UserCreateSchema = z.infer<typeof createUserSchema>;
  const {
    register,
    handleSubmit,
    getValues,
    setError,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<UserCreateSchema>({
    resolver: standardSchemaResolver(createUserSchema),
  });
  const onSubmit = async (data: UserCreateSchema) => {
    const currentLanguage = localStorage.getItem('locale') || 'en';
    const user = new UserCreate(data.email, data.password, currentLanguage);

    try {
      await createUser(user);
    } catch (error) {
      if (error instanceof AxiosError) {
        if (error.response?.status === 429) {
          setError('email', {message: t('tooManyRequests')});
          return;
        }

        if (error.response?.status === 400) {
          if (error.response.data?.errors[0]?.code === 'email_already_used') {
            setError('email', {message: t('emailAlreadyExists')});
            return;
          }

          if (error.response.data?.errors[0]?.code === 'password_requirement_not_met') {
            setError('password', {message: t('passwordRequirementNotMet')});
            return;
          }
        }
      }
      setError('email', {message: t('unknownError')});
    }
  };

  return (
    <main>
      <title>{t('title')}</title>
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
                          data-testid="signup-email"
                          autoFocus={true}
                          autoComplete="username"
                          {...register('email')}
                          className={clsx(['form-control form-floating border-0'], errors.email ? ' is-invalid' : '')}
                          placeholder={t('placeHolderEmail')}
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
                          data-testid="signup-password"
                          autoFocus={true}
                          autoComplete="new-password"
                          {...register('password')}
                          className={clsx(
                            ['form-control form-floating border-0'],
                            errors.password ? ' is-invalid' : ''
                          )}
                          placeholder={t('placeHolderPassword')}
                          type="password"
                        />
                        <label className="form-label" htmlFor="password">
                          {t('labelPassword')}
                        </label>
                        {errors.password && <div className="invalid-feedback">{errors.password.message}</div>}
                      </div>
                    </div>
                    <p className="m-1 float-end">
                      <Link href="/resend-activation" className="text-muted">
                        {t('resendActivationLink')}
                      </Link>
                    </p>
                  </div>
                  <Loader isLoading={isSubmitting} />
                  {(!isSubmitSuccessful || !isSubmitted) && (
                    <div className="row g-3 mt-1">
                      <div className="col g-3">
                        <button className="w-100 btn btn-md btn-warning" type="submit">
                          {t('signUpButton')}
                        </button>
                      </div>
                    </div>
                  )}
                  {isSubmitSuccessful && (
                    <div className="row g-3 justify-content-center">
                      <div className="col">
                        <p className="alert alert-success m-3">{t('successMessage', {email: getValues('email')})}</p>
                      </div>
                    </div>
                  )}
                  <hr />
                  {t.rich('hasAccount', {
                    link: children => (
                      <Link className="text-muted" href="/login">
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
  );
}
