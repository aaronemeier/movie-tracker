'use client';

import React, {useEffect, useState} from 'react';
import Loader from '@/components/Loader';
import {MediaSearchType} from '@/models/MediaItem';
import {useSearch} from '@/hooks/useSearch';
import {MediaSearchResponse} from '@/models/MediaSearchItem';
import {useTranslations} from 'next-intl';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import clsx from 'clsx';
import {Link, useRouter} from '@/i18n/navigation';
import styles from './SearchPage.module.scss';
import {useSearchParams} from 'next/navigation';
import {MediaImage} from '@/components/MediaImage';
import {AxiosError} from 'axios';

type Option = {
  label: string;
  value: number;
};

export default function SearchPage() {
  const t = useTranslations('SearchPage');
  const searchTypeOptions: Option[] = [
    {label: 'labelSearchAllMedia', value: MediaSearchType.ALL.valueOf()},
    {label: 'labelSearchMovie', value: MediaSearchType.MOVIE.valueOf()},
    {label: 'labelSearchTV', value: MediaSearchType.SHOW.valueOf()},
    {label: 'labelSearchIMDB', value: MediaSearchType.IMDB.valueOf()},
  ];
  const searchSchema = z.object({
    query: z.string().min(1),
    mediaType: z.string(),
  });
  type SearchSchema = z.infer<typeof searchSchema>;
  const {
    register,
    handleSubmit,
    setValue,
    getValues,
    setError,
    formState: {errors},
  } = useForm<SearchSchema>({
    resolver: standardSchemaResolver(searchSchema),
  });

  const [isLoading, setIsLoading] = useState(true);
  const {search} = useSearch();
  const [mediaSearchResponse, setMediaSearchResponse] = useState<MediaSearchResponse>();

  const searchParams = useSearchParams();
  const initialQuery = searchParams.get('query') || '';
  const initialPage = searchParams.get('page') || '1';
  const initialMediaType = searchParams.get('type') || MediaSearchType.ALL;
  const router = useRouter();

  useEffect(() => {
    if (!initialQuery || initialQuery === '') {
      setError('query', {message: t('searchQueryRequired')});
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setIsLoading(false);
      return;
    }
    if (isNaN(Number(initialPage))) {
      setError('query', {message: t('invalidPageNumber')});
      setIsLoading(false);
      return;
    }
    if (!Object.keys(MediaSearchType).includes(initialMediaType.toString())) {
      setError('mediaType', {message: t('invalidMediaType')});
      setIsLoading(false);
      return;
    }

    const cleanQuery = initialQuery.trim();
    const cleanPage = Number(initialPage);
    const cleanMediaType = Number((initialMediaType as keyof typeof MediaSearchType) ?? MediaSearchType.ALL.valueOf());

    setValue('query', cleanQuery);
    setValue('mediaType', cleanMediaType.toString());

    // eslint-disable-next-line react-hooks/immutability
    doSearch(cleanQuery, cleanPage, cleanMediaType).catch(console.error);

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialPage, initialQuery, initialMediaType]);

  const doSearch = async (query: string, page: number, mediaType: MediaSearchType) => {
    try {
      const response = await search(query, page, mediaType);
      setMediaSearchResponse(response);
    } catch (error) {
      if (
        error instanceof AxiosError &&
        error.response?.status === 400 &&
        error?.response?.data?.errors?.query[0]?.code === 'invalid_imdb_id'
      ) {
        setError('query', {message: t('invalidIMDBId')});
      } else {
        setError('query', {message: t('unknownError')});
      }
    } finally {
      setIsLoading(false);
    }
  };

  const onSubmit = async (data: SearchSchema) => {
    const newQuery = data.query.trim();
    if (newQuery === '') {
      setError('query', {message: t('searchQueryRequired')});
      return;
    }

    router.push({pathname: '/search', query: {query: newQuery, type: data.mediaType, page: 1}});
  };

  const navigatePage = (pageNumber: number) => {
    router.push({
      pathname: '/search',
      query: {
        query: getValues('query'),
        page: pageNumber,
      },
    });
  };

  const hasResults = Boolean(mediaSearchResponse?.results.length ?? 0 !== 0);
  const page = mediaSearchResponse?.page ?? 1;

  return (
    <main>
      <section className="py-5 container">
        <div className="row">
          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <Loader isLoading={isLoading} className="g-3" />
                {!isLoading && (
                  <div>
                    <div className="row">
                      <form onSubmit={handleSubmit(onSubmit)} className="p-4 p-md-5 rounded-3 b-p border-0">
                        <div className="row pt-1 pb-1 pe-5 ps-2 pe-lg-0">
                          <div className="col-4 col-md-3 col-xl-1 p-0 m-0">
                            <select
                              {...register('mediaType')}
                              className={clsx(
                                ['form-select form-control rounded-0 has-validation', styles.search],
                                errors.query ? ' is-invalid' : ''
                              )}>
                              {searchTypeOptions.map(option => (
                                <option key={option.value} value={option.value}>
                                  {t(option.label)}
                                </option>
                              ))}
                            </select>
                            {errors.mediaType && (
                              <div className="invalid-feedback mt-1">{errors.mediaType.message}</div>
                            )}
                          </div>
                          <div className="col-7 col-md-8 col-xl-10 p-0 m-0">
                            <input
                              {...register('query')}
                              className={clsx(
                                ['form-control search rounded-0 has-validation'],
                                errors.query ? ' is-invalid' : ''
                              )}
                              placeholder={t('placeHolderSearch')}
                              type="search"
                            />
                            {errors.query && <div className="invalid-feedback mt-1">{errors.query.message}</div>}
                          </div>
                          <div className="col-1 p-0 m-0 ">
                            <button className="btn btn-warning rounded-0" type="submit">
                              <svg
                                className="feather feather-search"
                                fill="none"
                                height="24"
                                stroke="currentColor"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth="2"
                                viewBox="0 0 24 24"
                                width="24"
                                xmlns="http://www.w3.org/2000/svg">
                                <circle cx="11" cy="11" r="8"></circle>
                                <line x1="21" x2="16.65" y1="21" y2="16.65"></line>
                              </svg>
                            </button>
                          </div>
                        </div>
                      </form>
                    </div>
                    <div className="row table-responsive">
                      <table data-testid="search-results" className={clsx(['table'], styles.mediaWidget)}>
                        <tbody>
                          {(hasResults && (
                            <>
                              {mediaSearchResponse?.results.map((item, i) => {
                                return (
                                  <tr key={`${item.imdbId}-${i}`} className="border-0 border-dark" role="button">
                                    <td>
                                      <Link
                                        href={{
                                          pathname: '/title/[id]',
                                          params: {id: item.imdbId},
                                        }}
                                        className="text-decoration-none">
                                        <MediaImage item={item} />
                                      </Link>
                                    </td>
                                    <td>
                                      <Link
                                        href={{
                                          pathname: '/title/[id]',
                                          params: {id: item.imdbId},
                                        }}
                                        className="text-decoration-none">
                                        <div className={styles.mediaWidgetTitle}>
                                          {`${item.title} (${item.yearStart})`}
                                        </div>
                                      </Link>
                                    </td>
                                  </tr>
                                );
                              })}
                            </>
                          )) || (
                            <tr className="border-0 border-dark">
                              <td> {t('noResultsFound')}</td>
                              <td></td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </div>
                    {hasResults && (
                      <div className="row">
                        <div className="col">
                          <nav aria-label="pagination">
                            <ul className="pagination justify-content-center">
                              <li className={clsx(['page-item'], page <= 2 ? ' disabled' : '')}>
                                <button
                                  onClick={() => navigatePage(1)}
                                  className="page-link"
                                  role="button"
                                  tabIndex={-1}>
                                  <span aria-hidden="true">&laquo;</span>
                                </button>
                              </li>
                              <li className={clsx(['page-item'], page <= 1 ? ' disabled' : '')}>
                                <button onClick={() => navigatePage(page - 1)} className="page-link" role="button">
                                  Previous
                                </button>
                              </li>
                              <li
                                className={clsx(
                                  ['page-item'],
                                  mediaSearchResponse?.totalPages && page >= mediaSearchResponse.totalPages
                                    ? ' disabled'
                                    : ''
                                )}>
                                <button onClick={() => navigatePage(page + 1)} className="page-link" role="button">
                                  Next
                                </button>
                              </li>
                              <li
                                className={clsx(
                                  ['page-item'],
                                  mediaSearchResponse?.totalPages && page >= mediaSearchResponse.totalPages - 1
                                    ? ' disabled'
                                    : ''
                                )}>
                                <button
                                  onClick={() => navigatePage(mediaSearchResponse?.totalPages ?? 0)}
                                  className="page-link"
                                  role="button">
                                  <span aria-hidden="true">&raquo;</span>
                                </button>
                              </li>
                            </ul>
                          </nav>
                        </div>
                        <div className="row text-center pb-3">
                          <div className="col">
                            {t('searchResultsCount', {
                              page: page,
                              totalPages: mediaSearchResponse?.totalPages ?? 0,
                            })}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
