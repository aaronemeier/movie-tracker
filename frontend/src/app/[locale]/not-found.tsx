import {Link} from '@/i18n/navigation';
import Image from 'next/image';
import SearchBar from '@/components/media/SearchBar';
import {useTranslations} from 'next-intl';
import notFoundImage from '@/assets/404.gif';

export default function NotFoundPage() {
  const t = useTranslations('NotFoundPage');

  return (
    <main>
      <title>{t('title')}</title>
      <section className="text-center container">
        <div className="row py-lg-5">
          <div className="col-lg-6 col-md-8 mx-auto">
            <div className="mx-auto">
              <div>
                <h2 className="fw-light">{t('title')}</h2>
                <p className="lead">
                  {t('message')}
                  <br />
                  {t.rich('backToHome', {
                    link: children => (
                      <Link className="text-danger" href="/">
                        {children}
                      </Link>
                    ),
                  })}
                </p>
                <Image src={notFoundImage} alt={t('title')} priority unoptimized />
              </div>
              <SearchBar />
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
