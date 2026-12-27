'use client';

import React from 'react';
import {useTranslations} from 'next-intl';
import {useForm} from 'react-hook-form';
import {zodResolver} from '@hookform/resolvers/zod';
import clsx from 'clsx';
import Loader from '@/components/Loader';
import {AxiosError} from 'axios';
import {z} from 'zod';
import {useUser} from '@/hooks/useUser';

export default function ResetPasswordRequestPage() {
  const t = useTranslations('ResetPasswordRequestPage');
  const passwordRequestSchema = z.object({
    email: z.email(t('invalidEmail')),
  });
  type PasswordRequestSchema = z.infer<typeof passwordRequestSchema>;
  const {
    register,
    handleSubmit,
    getValues,
    setError,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<PasswordRequestSchema>({
    resolver: zodResolver(passwordRequestSchema),
  });
  const {resetPassword} = useUser();

  const onSubmit = async (data: PasswordRequestSchema) => {
    try {
      await resetPassword(data.email);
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
      <Loader isLoading={isSubmitting} />
      <section className="container">
        <div className="row justify-content-center">
          <div className="col-xl-4 col-lg-5 col-md-7 col-sm-10">
            <div className="card border-0 ">
              <div className="card-body p-0">
                <form className="p-4 p-md-5 rounded-3 bg-p border-0" onSubmit={handleSubmit(onSubmit)}>
                  <p>{t('introText')}</p>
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
                  {((!isSubmitted || !isSubmitSuccessful) && (
                    <div className="row g-3 mt-1">
                      <div className="col g-3">
                        <button className="w-100 btn btn-md btn-warning" type="submit">
                          {t('sendPasswordResetButton')}
                        </button>
                      </div>
                    </div>
                  )) || (
                    <div className="row g-3 justify-content-center">
                      <div className="col">
                        <p className="alert alert-success m-3">{t('successMessage', {email: getValues('email')})}</p>
                      </div>
                    </div>
                  )}
                </form>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
