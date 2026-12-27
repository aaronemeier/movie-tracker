'use client';

import React from 'react';
import {useTranslations} from 'next-intl';
import {z} from 'zod';
import {Constants, ValidationRules} from '@/config';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import {useUser} from '@/hooks/useUser';
import {useForm} from 'react-hook-form';
import clsx from 'clsx';
import {AxiosError} from 'axios';
import Loader from '@/components/Loader';
import {useAuth} from '@/hooks/useAuth';

export default function PasswordSettingsPage() {
  const t = useTranslations('PasswordSettingsPage');
  const {updatePassword} = useUser();
  const passwordUpdateSchema = z.object({
    currentPassword: z.string().min(1, {message: t('currentPasswordRequired')}),
    newPassword: z
      .string()
      .min(ValidationRules.PASSWORD_MIN_LENGTH, {
        message: t('newPasswordMinLength', {count: ValidationRules.PASSWORD_MIN_LENGTH}),
      })
      .max(ValidationRules.PASSWORD_MAX_LENGTH, {
        message: t('newPasswordMaxLength', {count: ValidationRules.PASSWORD_MAX_LENGTH}),
      }),
    confirmNewPassword: z.string().min(1, {message: t('confirmNewPasswordRequired')}),
  });
  type PasswordUpdateSchema = z.infer<typeof passwordUpdateSchema>;
  const {
    register,
    handleSubmit,
    setError,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<PasswordUpdateSchema>({
    resolver: standardSchemaResolver(passwordUpdateSchema),
  });
  const {logout} = useAuth();

  const onSubmit = async (data: PasswordUpdateSchema) => {
    if (data.newPassword !== data.confirmNewPassword) {
      setError('confirmNewPassword', {message: t('passwordsMustMatch')});
      return;
    }
    try {
      await updatePassword(data.currentPassword, data.newPassword);
      setTimeout(() => {
        logout().catch(console.error);
      }, Constants.REDIRECT_TIMEOUT_SECONDS * 1000);
    } catch (error) {
      if (error instanceof AxiosError) {
        if (error.response?.status === 400) {
          if (error.response.data?.errors[0]?.code === 'invalid_password') {
            setError('currentPassword', {message: t('currentPasswordInvalid')});
            return;
          }

          if (error.response.data?.errors[0]?.code === 'password_requirement_not_met') {
            setError('newPassword', {message: t('passwordRequirementNotMet')});
            return;
          }
        }
      }
      setError('currentPassword', {message: t('unknownError')});
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      <Loader isLoading={isSubmitting} />
      <form onSubmit={handleSubmit(onSubmit)}>
        {!isSubmitting && isSubmitted && !isSubmitSuccessful && (
          <p className="alert alert-danger m-3">{t('passwordChangeError')}</p>
        )}
        {!isSubmitting && isSubmitted && isSubmitSuccessful && (
          <p className="alert alert-success m-3">
            {t('passwordChangeSuccess', {count: Constants.REDIRECT_TIMEOUT_SECONDS})}
          </p>
        )}
        <div className="row g-3">
          <div className="col">
            <div className="form-group form-floating has-validation m-1">
              <input
                autoComplete="current-password"
                {...register('currentPassword')}
                className={clsx(['form-control form-floating border-0', errors.currentPassword ? ' is-invalid' : ''])}
                type="password"
              />
              <label className="form-label" htmlFor="currentPassword">
                {t('labelCurrentPassword')}
              </label>
              {errors.currentPassword && <div className="invalid-feedback">{errors.currentPassword.message}</div>}
            </div>
          </div>
        </div>

        <div className="row-3">
          <div className="col">
            <div className="form-group form-floating has-validation m-1">
              <input
                autoComplete="new-password"
                {...register('newPassword')}
                className={clsx(['form-control form-floating border-0', errors.newPassword ? ' is-invalid' : ''])}
                type="password"
              />
              <label className="form-label" htmlFor="newPassword">
                {t('labelNewPassword')}
              </label>
              {errors.newPassword && <div className="invalid-feedback">{errors.newPassword.message}</div>}
            </div>
          </div>
        </div>
        <div className="row-3">
          <div className="col">
            <div className="form-group form-floating has-validation m-1">
              <input
                autoComplete="new-password"
                {...register('confirmNewPassword')}
                className={clsx([
                  'form-control form-floating border-0',
                  errors.confirmNewPassword ? ' is-invalid' : '',
                ])}
                type="password"
              />
              <label className="form-label" htmlFor="confirmNewPassword">
                {t('labelConfirmNewPassword')}
              </label>
              {errors.confirmNewPassword && <div className="invalid-feedback">{errors.confirmNewPassword.message}</div>}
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
