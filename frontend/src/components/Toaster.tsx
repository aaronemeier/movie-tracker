'use client';

import {useToastDispatch, useToaster} from '@/context/ToasterContext';

export default function Toaster() {
  const toast = useToaster();
  const dispatch = useToastDispatch();

  const getClassNamesToast = () => {
    const classNames = 'toast show';
    if (toast.isShown) {
      return classNames + ' toast show';
    } else if (toast.type === 'success') {
      return classNames + ' toast hide bg-success text-gray';
    }
    return classNames + ' toast hide bg-danger';
  };

  const getClassNamesHeader = () => {
    const classNames = 'toast-header';
    if (toast.type === 'success') {
      return classNames + ' bg-success text-white';
    }
    return classNames + ' bg-danger text-black';
  };

  const getClassNamesBody = () => {
    const classNames = 'toast-body';
    if (toast.type === 'success') {
      return classNames + ' alert-success';
    }
    return classNames + ' alert-danger';
  };

  const close = () => {
    dispatch({
      type: 'HIDE',
    });
  };
  return (
    <>
      {toast.isShown && (
        <>
          <div className="position-fixed bottom-0 end-0 p-3 toaster">
            <div
              aria-atomic="true"
              aria-live="assertive"
              className={getClassNamesToast()}
              data-autohide="false"
              role="alert">
              <div className={getClassNamesHeader()}>
                <strong className="me-auto">{toast.title}</strong>
                <button aria-label="Close" className="btn-close" onClick={close} type="button"></button>
              </div>
              <div className={getClassNamesBody()}>{toast.message}</div>
            </div>
          </div>
        </>
      )}
    </>
  );
}
