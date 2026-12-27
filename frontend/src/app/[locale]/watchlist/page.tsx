'use client';

import React, {useEffect, useState} from 'react';
import Loader from '@/components/Loader';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import {useTranslations} from 'next-intl';
import {z} from 'zod';
import {Link, useRouter} from '@/i18n/navigation';
import clsx from 'clsx';
import {MediaSubscription, MediaSubscriptionResponse} from '@/models/MediaSubscription';
import {useMediaSubscription} from '@/hooks/useMediaSubscription';
import {useSearchParams} from 'next/navigation';
import {useToastDispatch} from '@/context/ToasterContext';
import {MediaImage} from '@/components/MediaImage';

export default function WatchlistPage() {
  const t = useTranslations('WatchlistPage');

  const searchSchema = z.object({
    query: z.string().max(200, t('searchQueryInvalidMaxLength', {count: 200})),
  });
  type SearchSchema = z.infer<typeof searchSchema>;
  const {
    register,
    handleSubmit,
    setValue,
    formState: {errors},
  } = useForm<SearchSchema>({
    resolver: standardSchemaResolver(searchSchema),
  });
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const [mediaSubscriptionResponse, setMediaSubscriptionResponse] = useState<MediaSubscriptionResponse>();
  const {getSubscriptions, deleteSubscription} = useMediaSubscription();
  const searchParams = useSearchParams();
  const query = searchParams.get('query') || '';
  const page = parseInt(searchParams.get('page') || '1', 10);
  const toast = useToastDispatch();

  useEffect(() => {
    setValue('query', query);
    // eslint-disable-next-line react-hooks/immutability
    fetchMediaSubscriptions();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [query, page]);

  const fetchMediaSubscriptions = () => {
    getSubscriptions(page, query)
      .then(response => {
        setMediaSubscriptionResponse(response);
      })
      .finally(() => {
        setIsLoading(false);
      });
  };

  const onSubmit = async (data: SearchSchema) => {
    if (!data.query || data.query.trim() === '') {
      router.push('/watchlist');
      return;
    }

    router.push({
      pathname: '/watchlist',
      query: {query: data.query, page: 1},
    });
  };

  const onDeleteSubscription = async (uuid: string | null) => {
    if (!uuid) {
      return;
    }
    try {
      await deleteSubscription(uuid);
      fetchMediaSubscriptions();
    } catch (error) {
      console.error(error);
      toast({
        type: 'SHOW',
        payload: {
          title: t('errorDeletingSubscriptionTitle'),
          message: t('errorDeletingSubscriptionMessage'),
          type: 'error',
        },
      });
    }
  };

  const navigatePage = (newPage: number) => {
    router.push({
      pathname: '/watchlist',
      query: {query, page: newPage},
    });
  };

  const totalPages = mediaSubscriptionResponse ? mediaSubscriptionResponse.totalPages : 0;
  const subscriptions = mediaSubscriptionResponse?.results ?? [];

  return (
    <main>
      <title>{t('title')}</title>
      <section className="py-5 container">
        <div className="row">
          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <Loader isLoading={isLoading} className="g-3" />
                {!isLoading && (
                  <>
                    <div className="row">
                      <div className="col-12">
                        <div className="row col">
                          <form onSubmit={handleSubmit(onSubmit)}>
                            <input
                              data-testid="search"
                              autoFocus={true}
                              {...register('query')}
                              className={clsx(
                                ['form-control mb-3 rounded form-floating border-0'],
                                errors.query ? ' is-invalid' : ''
                              )}
                              placeholder={t('searchPlaceholder')}
                              type="search"
                            />
                          </form>
                        </div>
                        <div data-testid="watchlist" className="row table-responsive-sm">
                          <table className="table media-widget">
                            <tbody>
                              {subscriptions.map((subscription: MediaSubscription) => (
                                <tr key={subscription.uuid} className="border-0 border-dark">
                                  <td role="button" className="d-none d-sm-block">
                                    <Link
                                      href={{
                                        pathname: '/title/[id]',
                                        params: {id: subscription.media!.imdbId},
                                      }}
                                      className="text-decoration-none">
                                      <MediaImage item={subscription.media} />
                                    </Link>
                                  </td>
                                  <td>
                                    <Link
                                      href={{
                                        pathname: '/title/[id]',
                                        params: {id: subscription.media!.imdbId},
                                      }}
                                      className="text-decoration-none">
                                      <div className="media-widget-title mt-2">
                                        {subscription.media?.title}
                                        {subscription.media?.yearStart && ` (${subscription.media?.yearStart})`}
                                      </div>
                                    </Link>
                                  </td>
                                  <td onClick={() => onDeleteSubscription(subscription.uuid)} role="button" id="remove">
                                    <button
                                      data-testid={`remove-from-watchlist-${subscription.media?.imdbId}`}
                                      className="btn btn-sm btn-outline-danger mt-2 rounded-circle border-0">
                                      <i className="bi bi-x-circle"></i>
                                    </button>
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    </div>
                    <div className="row">
                      <div className="col">
                        <nav aria-label="pagination">
                          <ul className="pagination justify-content-center">
                            <li className={'page-item' + (page <= 2 ? ' disabled' : '')}>
                              <button onClick={() => navigatePage(1)} className="page-link" role="button" tabIndex={-1}>
                                <span aria-hidden="true">&laquo;</span>
                              </button>
                            </li>
                            <li className={'page-item' + (page <= 0 ? ' disabled' : '')}>
                              <button onClick={() => navigatePage(page - 1)} className="page-link" role="button">
                                {t('previousButton')}
                              </button>
                            </li>
                            <li className={'page-item' + (page >= totalPages ? ' disabled' : '')}>
                              <button onClick={() => navigatePage(page + 1)} className="page-link" role="button">
                                {t('nextButton')}
                              </button>
                            </li>
                            <li className={'page-item' + (page >= totalPages ? ' disabled' : '')}>
                              <button onClick={() => navigatePage(totalPages)} className="page-link" role="button">
                                <span aria-hidden="true">&raquo;</span>
                              </button>
                            </li>
                          </ul>
                        </nav>
                      </div>
                    </div>
                    <div className="row text-center pb-3">
                      <div className="col">{t('pageInfo', {page: page, totalPages})}</div>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
