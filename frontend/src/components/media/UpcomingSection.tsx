'use client';

import {Link} from '@/i18n/navigation';
import styles from './UpcomingSection.module.scss';
import clsx from 'clsx';
import {useEffect, useState} from 'react';
import {useMedia} from '@/hooks/useMedia';
import {MediaItem} from '@/models/MediaItem';
import {useTranslations} from 'next-intl';
import Loader from '@/components/Loader';
import ImageWithFallback from '@/components/ImageWithFallback';

export default function UpcomingSection() {
  const t = useTranslations('UpcomingSection');
  const {getUpcomingMedia} = useMedia();
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoaded, setIsLoaded] = useState(false);
  const [items, setItems] = useState<MediaItem[]>([]);

  useEffect(() => {
    if (isLoaded) {
      return;
    }
    // eslint-disable-next-line react-hooks/immutability
    loadUpcomingItems(currentPage).catch(console.error);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const loadUpcomingItems = async (page: number) => {
    const response = await getUpcomingMedia(page);
    setItems(items => {
      if (page == 1) {
        return response.results;
      }
      return [...items, ...response.results];
    });
    setCurrentPage(response.page);
    setTotalPages(response.totalPages);
    setIsLoading(false);
    setIsLoaded(true);
  };

  const loadMoreItems = () => {
    setIsLoading(true);
    loadUpcomingItems(currentPage + 1).catch(console.error);
  };

  return (
    <>
      <section className="py-5">
        <div className="container mt-5">
          <hr />
          {!isLoading && (
            <div className="row row-cols-2 row-cols-sm-3 row-cols-md-5 row-cols-xl-6 g-3">
              {items.map(item => {
                return (
                  <Link
                    href={{
                      pathname: '/title/[id]',
                      params: {id: item.imdbId},
                    }}
                    className="col"
                    role="button"
                    key={item.imdbId}>
                    <div className={clsx(['card'], styles.card)}>
                      <ImageWithFallback
                        src={item.imageUrl}
                        alt={item.title}
                        width="300"
                        height="533"
                        priority
                        className={clsx(['img-fluid rounded-0 card-img'], styles.image)}
                      />
                      <div className={clsx(['card-img-overlay'], styles.overlay)}>
                        <h5 className=" card-text text-center card-title">
                          {item.title} ({item.yearStart})
                        </h5>
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
          <Loader isLoading={isLoading} />
        </div>
      </section>
      {currentPage < totalPages && (
        <div className="text-center m-5">
          <button onClick={loadMoreItems} className="btn btn-primary">
            {t('loadMoreButton')}
          </button>
        </div>
      )}
    </>
  );
}
