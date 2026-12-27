import {useTranslations} from 'next-intl';
import React, {useRef, useState} from 'react';
import {useAuth} from '@/hooks/useAuth';
import {useUser} from '@/hooks/useUser';
import {Constants} from '@/config';

interface DeleteUserAccountProps {
  id?: string;
  className?: string;
  tabIndex?: number;
}

export function DeleteUserAccount({id, className, tabIndex}: DeleteUserAccountProps) {
  const t = useTranslations('DeleteUserAccountModal');
  const [submitted, setSubmitted] = useState(false);
  const [submitSuccessful, setSubmitSuccessful] = useState(false);
  const {logout} = useAuth();
  const {deleteCurrentUser} = useUser();
  const closeRef = useRef<HTMLButtonElement>(null);

  const onSubmit = async () => {
    try {
      await deleteCurrentUser();
      setSubmitSuccessful(true);
      setTimeout(() => {
        logout().catch(console.error);
        if (closeRef && closeRef.current) {
          closeRef.current.click();
        }
      }, Constants.REDIRECT_TIMEOUT_SECONDS * 1000);
    } catch {
      setSubmitSuccessful(false);
    } finally {
      setSubmitted(true);
    }
  };

  return (
    <div className={className} id={id} tabIndex={tabIndex}>
      <div className="modal-dialog modal-fullscreen-md-down">
        <div className="modal-content">
          <div className="modal-header">
            <h5 className="modal-title" id="deleteUserModalLabel">
              {t('title')}
            </h5>
            <button className="btn-close" data-bs-dismiss="modal" type="button"></button>
          </div>
          <div className="modal-body">
            {(!submitted && (
              <p>
                {t.rich('confirmation', {
                  strong: children => <strong>{children}</strong>,
                })}
              </p>
            )) ||
              (submitSuccessful && (
                <p className="alert alert-success m-3">{t('success', {count: Constants.REDIRECT_TIMEOUT_SECONDS})}</p>
              )) || <p className="alert alert-danger m-3">{t('error')}</p>}
          </div>
          <div className="modal-footer">
            <button className="btn btn-secondary float-start" data-bs-dismiss="modal" type="button" ref={closeRef}>
              {t('cancel')}
            </button>
            <button onClick={onSubmit} className="btn btn-danger float-end" type="button">
              {t('confirm')}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
