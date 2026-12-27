import clsx from 'clsx';
import {useTranslations} from 'next-intl';

export default function Loader({className, isLoading}: {className?: string; isLoading?: boolean}) {
  const t = useTranslations('Loader');

  return (
    <>
      {isLoading && (
        <div className={clsx(['row text-center', className])}>
          <div className="col">
            <div className="text-center spinner-border" role="status">
              <span className="visually-hidden">{t('loading')}</span>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
