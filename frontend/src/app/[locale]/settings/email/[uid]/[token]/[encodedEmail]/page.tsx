'use client';

import React, {useEffect, useState} from 'react';
import {useParams} from 'next/navigation';
import {useTranslations} from 'next-intl';
import {useUser} from '@/hooks/useUser';
import {AxiosError} from 'axios';
import {Constants} from '@/config';
import {useAuth} from '@/hooks/useAuth';

export default function EmailSettingsConfirmationPage() {
  const t = useTranslations('EmailSettingsConfirmationPage');
  const {uid, token, encodedEmail}: {uid: string; token: string; encodedEmail: string} = useParams();
  const [submitted, setSubmitted] = useState(false);
  const [submittedSuccess, setSubmittedSuccess] = useState(false);
  const {confirmEmailUpdate} = useUser();
  const [email, setEmail] = useState('');
  const {logout} = useAuth();
  const [error, setError] = useState<string | null>();

  useEffect(() => {
    // eslint-disable-next-line react-hooks/immutability
    onSubmit().catch(console.error);

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const onSubmit = async () => {
    const decodedEmail = Buffer.from(encodedEmail, 'base64').toString('ascii');
    setEmail(decodedEmail);

    if (!uid || !token || !decodedEmail) {
      console.log(`Missing uid, token or decodedEmail: ${uid}, ${token}, ${decodedEmail}`);
      setSubmittedSuccess(false);
      return;
    }

    try {
      await confirmEmailUpdate(uid, token, decodedEmail);
      setSubmittedSuccess(true);
      setTimeout(() => {
        logout().catch(console.error);
      }, Constants.REDIRECT_TIMEOUT_SECONDS * 1000);
    } catch (error) {
      if (error instanceof AxiosError) {
        if (error.response?.status === 400) {
          if (
            error.response.data?.errors[0]?.code === 'invalid_uid' ||
            error.response.data?.errors[0]?.code === 'invalid_token'
          ) {
            setError('invalidTokenOrUid');
            return;
          }
        }
      }
      setSubmittedSuccess(false);
    } finally {
      setSubmitted(true);
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      {submitted && !submittedSuccess && (
        <>
          <div className="alert alert-danger m-3">{(error && t(error)) || t('emailActivationError')}</div>
          <div className="row g-3"></div>
          <hr />
          <button onClick={() => onSubmit()} className="btn btn-warning float-end" type="submit">
            {t('buttonRetry')}
          </button>
        </>
      )}
      {submitted && submittedSuccess && (
        <>
          <div className="alert alert-success m-3">
            {t('emailActivationSuccess', {email: email, count: Constants.REDIRECT_TIMEOUT_SECONDS})}
          </div>
        </>
      )}
    </>
  );
}
