'use client';

import React from 'react';
import {useTranslations} from 'next-intl';
import {useUser} from '@/hooks/useUser';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import clsx from 'clsx';
import Loader from '@/components/Loader';
import {AxiosError} from 'axios';

export default function EmailSettingsPage() {
  const t = useTranslations('EmailSettingsPage');
  const {updateEmail} = useUser();
  const emailUpdateSchema = z.object({
    currentPassword: z.string().min(1, {message: t('currentPasswordRequired')}),
    newEmail: z.email(t('invalidEmail')),
  });
  type EmailUpdateSchema = z.infer<typeof emailUpdateSchema>;
  const {
    register,
    handleSubmit,
    setError,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<EmailUpdateSchema>({
    resolver: standardSchemaResolver(emailUpdateSchema),
  });

  const onSubmit = async (data: EmailUpdateSchema) => {
    try {
      await updateEmail(data.currentPassword, data.newEmail);
    } catch (error) {
      if (error instanceof AxiosError) {
        if (error.response?.status === 400) {
          if (error.response.data?.errors[0]?.code === 'invalid_password') {
            setError('currentPassword', {message: t('invalidPassword')});
            return;
          }
        }

        setError('newEmail', {message: t('unknownError')});
      }
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      <Loader isLoading={isSubmitting} />
      <form onSubmit={handleSubmit(onSubmit)}>
        {!isSubmitting && isSubmitted && !isSubmitSuccessful && (
          <div className="alert alert-danger m-3">{t('emailChangeError')}</div>
        )}
        {!isSubmitting && isSubmitted && isSubmitSuccessful && (
          <div className="alert alert-success m-3">{t('emailChangeSuccess')}</div>
        )}

        <div className="row g-3">
          <div className="col">
            <div className="form-group form-floating has-validation m-1">
              <input
                autoComplete="current-password"
                {...register('currentPassword')}
                className={clsx(['form-control form-floating border-0', errors.currentPassword ? ' is-invalid' : ''])}
                type="password"
                required
              />
              <label className="form-label" htmlFor="currentPassword">
                {t('labelCurrentPassword')}
              </label>
              {errors.currentPassword && <div className="invalid-feedback">{errors.currentPassword.message}</div>}
            </div>
          </div>
        </div>

        <div className="row g-3">
          <div className="col">
            <div className="form-group form-floating has-validation m-1">
              <input
                autoComplete="new-email"
                {...register('newEmail')}
                className={clsx(['form-control form-floating border-0', errors.newEmail ? ' is-invalid' : ''])}
                required
              />
              <label className="form-label" htmlFor="newEmail">
                {t('labelNewEmail')}
              </label>
              {errors.newEmail && <div className="invalid-feedback">{errors.newEmail.message}</div>}
            </div>
          </div>
        </div>
        <hr />
        <button className="btn btn-warning float-end btn-sm" type="submit">
          {t('buttonSaveChanges')}
        </button>
      </form>
    </>
  );
}
