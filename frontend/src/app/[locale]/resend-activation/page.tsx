'use client';

import React from 'react';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import clsx from 'clsx';
import Loader from '@/components/Loader';
import {Link} from '@/i18n/navigation';
import {useUser} from '@/hooks/useUser';
import {AxiosError} from 'axios';
import {useTranslations} from 'next-intl';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';

export default function ResendActivationPage() {
  const t = useTranslations('ResendActivationPage');
  const {resendActivation} = useUser();
  const activationSchema = z.object({
    email: z.email(t('invalidEmail')),
  });
  type ActivationSchema = z.infer<typeof activationSchema>;
  const {
    register,
    handleSubmit,
    getValues,
    setError,
    formState: {errors, isSubmitting, isSubmitSuccessful},
  } = useForm<ActivationSchema>({
    resolver: standardSchemaResolver(activationSchema),
  });

  const onSubmit = async (data: ActivationSchema) => {
    try {
      await resendActivation(data.email);
    } catch (error) {
      if (error instanceof AxiosError && error.response?.status === 429) {
        setError('email', {message: t('tooManyRequests')});
      } else {
        setError('email', {message: t('unknownError')});
      }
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
                  <p className="g-3">{t('introText')}</p>
                  <div className="row g-3">
                    <div className="col">
                      <div className="form-floating has-validation m-1">
                        <input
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
                  <Loader isLoading={isSubmitting} />
                  <div className="row g-3 mt-1">
                    <div className="col g-3">
                      <button className="w-100 btn btn-md btn-warning" type="submit">
                        {t('resendActivationButton')}
                      </button>
                    </div>
                  </div>
                  {isSubmitSuccessful && (
                    <div className="row g-3 justify-content-center">
                      <div className="col">
                        <p className="alert alert-success m-3">
                          {t('activationEmailSent', {email: getValues('email')})}
                        </p>
                      </div>
                    </div>
                  )}
                  <hr />
                  {t.rich('signUpLink', {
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
  );
}
