'use client';

import React, {useEffect, useState} from 'react';
import {useTranslations} from 'next-intl';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import {useUser} from '@/hooks/useUser';
import {User} from '@/models/User';
import clsx from 'clsx';
import Loader from '@/components/Loader';
import {DeleteUserAccount} from '@/components/DeleteUserAccountModal';

export default function ProfileSettingsPage() {
  const t = useTranslations('ProfileSettingsPage');
  const [currentUser, setCurrentUser] = useState<User>();
  const {getCurrentUser, updateCurrentUser} = useUser();
  const [calendarUrl, setCalendarUrl] = useState<string>();
  const [isLoadingCurrentUser, setIsLoadingCurrentUser] = useState(true);

  useEffect(() => {
    getCurrentUser()
      .then(user => {
        setCurrentUser(user);
        // eslint-disable-next-line react-hooks/immutability
        setValue('calendarEnabled', user!.calendarEnabled);
        setValue('sendNotifications', user!.sendNotifications);
        setValue('sendDailyNotifications', user!.sendDailyNotifications);
        setCalendarUrl(user!.calendarUrl);
      })
      .finally(() => {
        setIsLoadingCurrentUser(false);
      });

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const profileUpdateSchema = z.object({
    calendarEnabled: z.boolean(),
    sendNotifications: z.boolean(),
    sendDailyNotifications: z.boolean(),
  });
  type ProfileUpdateSchema = z.infer<typeof profileUpdateSchema>;
  const {
    register,
    handleSubmit,
    getValues,
    setError,
    setValue,
    trigger,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<ProfileUpdateSchema>({
    resolver: standardSchemaResolver(profileUpdateSchema),
  });

  const onSubmit = async (data: ProfileUpdateSchema) => {
    if (!currentUser) {
      return;
    }
    // eslint-disable-next-line react-hooks/immutability
    currentUser.calendarEnabled = data.calendarEnabled;
    currentUser.sendNotifications = data.sendNotifications;
    currentUser.sendDailyNotifications = data.sendDailyNotifications;

    try {
      const updatedUser = await updateCurrentUser(currentUser);
      setCurrentUser(updatedUser);
    } catch (error) {
      console.log(error);
      setError('calendarEnabled', {message: t('unknownError')});
    }
  };

  const copyCalendarUrl = async () => {
    try {
      await navigator.clipboard.writeText(calendarUrl!);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      <Loader isLoading={isSubmitting} />
      {currentUser && (
        <form onSubmit={handleSubmit(onSubmit)}>
          {isSubmitted && (
            <div>
              {(!isSubmitSuccessful && <p className="alert alert-danger m-3">{t('errorUpdateProfile')}</p>) || (
                <p className="alert alert-success m-3">{t('successUpdateProfile')}</p>
              )}
            </div>
          )}
          <div className="row g-3">
            <div className="col">
              <div className="form-check m-1">
                <input
                  data-testid="calendar-enabled"
                  className={clsx(['form-check-input'], errors.calendarEnabled ? ' is-invalid' : '')}
                  {...register('calendarEnabled')}
                  type="checkbox"
                  onClick={() => {
                    trigger('calendarEnabled').catch(console.error);
                  }}
                />
                <label className="form-check-label" htmlFor="calendarEnabled">
                  {t('labelCalendarEnabled')}
                </label>
                <div className="invalid-feedback">
                  {errors.calendarEnabled && <div className="invalid-feedback">{errors.calendarEnabled.message}</div>}
                </div>
              </div>
            </div>
          </div>
          {currentUser && getValues('calendarEnabled') && currentUser.calendarEnabled && (
            <div className="row g-3">
              <div className="col">
                <div className="input-group m-1">
                  <span className="form-control border-0 col">{calendarUrl}</span>
                  <button
                    className="btn btn-dark"
                    type="button"
                    onClick={() => copyCalendarUrl()}
                    data-bs-toggle="tooltip"
                    data-bs-placement="bottom">
                    <i className="bi bi-clipboard"></i>
                  </button>
                </div>
              </div>
            </div>
          )}
          <div className="row g-3">
            <div className="col">
              <div className="form-check m-1">
                <input
                  data-testid="notifications-enabled"
                  className={clsx(['form-check-input'], errors.sendNotifications ? ' is-invalid' : '')}
                  {...register('sendNotifications')}
                  type="checkbox"
                  onClick={() => {
                    trigger('sendNotifications').catch(console.error);
                  }}
                />
                <label className="form-check-label" htmlFor="sendNotification">
                  {t('labelSendCalendarNotifications')}
                </label>
                <div className="invalid-feedback">
                  {errors.sendNotifications && (
                    <div className="invalid-feedback">{errors.sendNotifications.message}</div>
                  )}
                </div>
              </div>
            </div>
          </div>
          <div className="row g-3">
            <div className="col">
              <div className="form-check m-1">
                <input
                  data-testid="daily-notifications-enabled"
                  disabled={!getValues('sendNotifications')}
                  {...register('sendDailyNotifications')}
                  className={clsx(['form-check-input'], errors.sendDailyNotifications ? ' is-invalid' : '')}
                  type="checkbox"
                />
                <label className="form-check-label" htmlFor="sendDailyNotifications">
                  {t('labelSendDailyNotifications')}
                </label>
                <div className="invalid-feedback">
                  {errors.sendDailyNotifications && (
                    <div className="invalid-feedback">{errors.sendDailyNotifications.message}</div>
                  )}
                </div>
              </div>
            </div>
          </div>
          <hr />
          <a
            className="float-start text-muted"
            href="#"
            data-bs-target="#deleteUserModal"
            data-bs-toggle="modal"
            type="button">
            {t('buttonDeleteAccount')}
          </a>
          <button className="btn btn-warning btn-sm float-end" type="submit">
            {t('buttonSaveChanges')}
          </button>
        </form>
      )}
      <DeleteUserAccount
        aria-hidden="true"
        aria-labelledby="deleteUserModalLabel"
        id="deleteUserModal"
        className="modal"
        tabIndex={-1}
      />
      <Loader isLoading={isLoadingCurrentUser} />
      {!isLoadingCurrentUser && !currentUser && <p className="alert alert-danger">{t('loadingError')}</p>}
    </>
  );
}
