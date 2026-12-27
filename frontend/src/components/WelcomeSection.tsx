import {Link} from '@/i18n/navigation';
import {useTranslations} from 'next-intl';

export default function WelcomeSection() {
  const t = useTranslations('WelcomeSection');

  return (
    <section className="py-5 text-center container">
      <div className="row ">
        <div data-testid="welcome" className="col-lg-6 col-md-8 mx-auto">
          <p className="lead text-muted">{t('welcome')}</p>
          <Link className="btn btn-light" href="/sign-up">
            {t('signUpButton')}
          </Link>
          <Link className="m-2 btn btn-warning" href="/login">
            {t('loginButton')}
          </Link>
        </div>
      </div>
    </section>
  );
}
