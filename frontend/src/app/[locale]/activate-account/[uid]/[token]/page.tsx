'use client';

import React, {useEffect, useState} from 'react';
import {Constants} from '@/config';
import Loader from '@/components/Loader';
import {useUser} from '@/hooks/useUser';
import {useParams} from 'next/navigation';
import {useRouter} from '@/i18n/navigation';
import {useTranslations} from 'next-intl';

export default function ActivateAccountPage() {
  const t = useTranslations('ActivateAccountPage');
  const [submitted, setSubmitted] = useState(false);
  const [success, setSuccess] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const {uid, token}: {uid: string; token: string} = useParams();
  const {activate} = useUser();
  const router = useRouter();

  useEffect(() => {
    if (uid && token) {
      // eslint-disable-next-line react-hooks/immutability
      activateAccount().catch(console.error);
    }

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const activateAccount = async () => {
    if (isLoading) {
      return;
    }
    setSubmitted(true);
    setIsLoading(true);

    try {
      await activate(uid, token);
      setTimeout(() => {
        router.push('/login');
      }, Constants.REDIRECT_TIMEOUT_SECONDS * 1000);
      setSuccess(true);
    } catch {
      setSuccess(false);
    } finally {
      setIsLoading(false);
    }
  };
  return (
    <main>
      <title>{t('title')}</title>
      <section className="container">
        <div className="row justify-content-center">
          <div className="col-xl-4 col-lg-5 col-md-7 col-sm-10">
            <div className="card border-0">
              <div className="card-body p-0">
                <div className="p-4 p-md-5 rounded-3 bg-p border-0">
                  <div className="row g-3 mt-1">
                    <div className="col">
                      {submitted && success && (
                        <div className="alert alert-success d-flex align-items-center" role="alert">
                          {t('success', {count: Constants.REDIRECT_TIMEOUT_SECONDS})}
                        </div>
                      )}
                      {submitted && !success && (
                        <>
                          <div className="alert alert-danger d-flex align-items-center" role="alert">
                            {t('error')}
                          </div>
                          <button className="w-100 btn btn-lg btn-warning" type="submit">
                            {t('tryAgain')}
                          </button>
                        </>
                      )}
                      <Loader isLoading={isLoading} />
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
