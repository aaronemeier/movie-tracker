'use client';

import React from 'react';
import {useTranslations} from 'next-intl';
import clsx from 'clsx';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {ValidationRules} from '@/config';
import Loader from '@/components/Loader';
import {Link} from '@/i18n/navigation';
import {AxiosError} from 'axios';
import {useUser} from '@/hooks/useUser';
import {useParams} from 'next/navigation';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';

export default function ResetPasswordConfirmationPage() {
  const {confirmPasswordReset} = useUser();
  const {uid, token}: {uid: string; token: string} = useParams();
  const t = useTranslations('ResetPasswordConfirmationPage');
  const passwordConfirmationSchema = z.object({
    newPassword: z
      .string()
      .min(ValidationRules.PASSWORD_MIN_LENGTH, {
        error: t('newPasswordMinLength', {count: ValidationRules.PASSWORD_MIN_LENGTH}),
      })
      .max(ValidationRules.PASSWORD_MAX_LENGTH, {
        error: t('newPasswordMaxLength', {count: ValidationRules.PASSWORD_MAX_LENGTH}),
      }),
    newPasswordConfirmation: z.string().min(1, {error: t('newPasswordConfirmationRequired')}),
  });

  type PasswordConfirmationSchema = z.infer<typeof passwordConfirmationSchema>;
  const {
    register,
    handleSubmit,
    setError,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<PasswordConfirmationSchema>({
    resolver: standardSchemaResolver(passwordConfirmationSchema),
  });

  const onSubmit = async (data: PasswordConfirmationSchema) => {
    if ((!uid && !token) || uid === '' || token === '') {
      setError('newPassword', {message: t('invalidTokenOrUid')});
      return;
    }
    if (data.newPassword !== data.newPasswordConfirmation) {
      setError('newPasswordConfirmation', {message: t('newPasswordConfirmationMismatch')});
      return;
    }
    try {
      await confirmPasswordReset(uid, token, data.newPassword);
    } catch (error) {
      if (error instanceof AxiosError && error.response?.status === 400) {
        if (error.response.data?.errors?.uid || error.response.data?.errors?.token) {
          setError('newPassword', {message: t('invalidTokenOrUid')});
        }
        if (error.response.data?.errors?.new_password) {
          setError('newPassword', {message: t('newPasswordInvalid')});
        }
      } else {
        setError('newPassword', {message: t('unknownError')});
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
                  <div className="row g-3">
                    <div className="col">
                      <div className="form-group form-floating has-validation m-1">
                        <input
                          autoFocus={true}
                          autoComplete="new-password"
                          {...register('newPassword')}
                          className={clsx(
                            ['form-control form-floating border-0'],
                            errors.newPassword ? ' is-invalid' : ''
                          )}
                          placeholder={t('placeholderNewPassword')}
                          type="password"
                        />
                        <label className="form-label" htmlFor="newPassword">
                          {t('labelNewPassword')}
                        </label>
                        {errors.newPassword && <div className="invalid-feedback">{errors.newPassword.message}</div>}
                      </div>
                    </div>
                  </div>
                  <div className="row g-3">
                    <div className="col">
                      <div className="form-group form-floating has-validation m-1">
                        <input
                          {...register('newPasswordConfirmation')}
                          className={clsx(
                            ['form-control form-floating border-0'],
                            errors.newPasswordConfirmation ? ' is-invalid' : ''
                          )}
                          placeholder={t('placeholderNewPasswordConfirmation')}
                          type="password"
                        />
                        <label className="form-label" htmlFor="newPassword">
                          {t('labelNewPasswordConfirmation')}
                        </label>
                        {errors.newPasswordConfirmation && (
                          <div className="invalid-feedback">{errors.newPasswordConfirmation.message}</div>
                        )}
                      </div>
                    </div>
                  </div>
                  <Loader isLoading={isSubmitting} />
                  {(!isSubmitted || !isSubmitSuccessful) && (
                    <div className="row g-3 mt-1">
                      <div className="col g-3">
                        <button className="w-100 btn btn-md btn-warning" type="submit">
                          {t('saveNewPasswordButton')}
                        </button>
                      </div>
                    </div>
                  )}
                  {isSubmitSuccessful && (
                    <div className="row g-3 justify-content-center">
                      <div className="col">
                        <p className="alert alert-success m-3">{t('successMessage')}</p>
                        <Link href="/login">{t('loginLink')}</Link>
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
