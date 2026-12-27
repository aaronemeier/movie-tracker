'use client';

import {useEffect, useState} from 'react';
import {useMediaSubscription} from '@/hooks/useMediaSubscription';
import {useMedia} from '@/hooks/useMedia';
import {useParams} from 'next/navigation';
import {MediaItem, MediaType} from '@/models/MediaItem';
import Image from 'next/image';
import Link from 'next/link';
import {Link as I18NLink} from '@/i18n/navigation';
import {MediaSubscription} from '@/models/MediaSubscription';
import {useToastDispatch} from '@/context/ToasterContext';
import {useFormatter, useTranslations} from 'next-intl';
import {useAuthProvider} from '@/context/AuthContext';
import Loader from '@/components/Loader';
import ImageWithFallback from '@/components/ImageWithFallback';

export default function MediaDetailPage() {
  const [isLoading, setIsLoading] = useState(true);
  const [item, setItem] = useState<MediaItem>();
  const {id} = useParams();
  const {getMediaItem, submitCheckMetadataJob} = useMedia();
  const {createSubscription, deleteSubscription} = useMediaSubscription();
  const toast = useToastDispatch();
  const t = useTranslations('MediaDetailPage');
  const {isLoading: isAuthLoading, isAuthenticated, isAdmin} = useAuthProvider();
  const format = useFormatter();

  useEffect(() => {
    // eslint-disable-next-line react-hooks/immutability
    fetchMediaItem();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const fetchMediaItem = () => {
    if (!id || typeof id !== 'string') {
      return;
    }
    getMediaItem(id)
      .then(media => {
        setItem(media);
      })
      .finally(() => {
        setIsLoading(false);
      });
  };
  const isShow = () => {
    return item?.mediaType == MediaType.SHOW;
  };

  const isEpisode = () => {
    return item?.mediaType == MediaType.EPISODE;
  };

  const isReleased = () => {
    return item?.isReleased ?? false;
  };

  const addToWatchList = async (id: string) => {
    const newSubscription = new MediaSubscription(null, id);
    try {
      const response = await createSubscription(newSubscription);
      if (response.media) {
        setItem(response.media);
      }
      toast({
        type: 'SHOW',
        payload: {
          title: 'Added to your watchlist successfully',
          message: 'Now you will receive notifications for this item once releases are available.',
          type: 'success',
        },
      });
    } catch (error) {
      console.error(error);
      toast({
        type: 'SHOW',
        payload: {
          title: 'Could not add to watchlist',
          message: 'There was an error, please try again',
          type: 'error',
        },
      });
    }
  };

  const removeFromWatchlist = async (id: string) => {
    try {
      await deleteSubscription(id);
      toast({
        type: 'SHOW',
        payload: {
          title: 'Removed from your watchlist',
          message: 'Now you will not receive any notifications for this item anymore.',
          type: 'success',
        },
      });
      fetchMediaItem();
    } catch (error) {
      console.error(error);
      toast({
        type: 'SHOW',
        payload: {
          title: 'Could not remove from watchlist',
          message: 'There was an error, please try again',
          type: 'error',
        },
      });
    }
  };

  const submitMetadataJob = async (id: string) => {
    try {
      await submitCheckMetadataJob(id);
      toast({
        type: 'SHOW',
        payload: {
          title: 'Metadata Job Success',
          message: 'Successfully submitted metadata job',
          type: 'success',
        },
      });
    } catch (error) {
      console.error(error);
      toast({
        type: 'SHOW',
        payload: {
          title: 'Metadata Job Error',
          message: 'There was an error, please try again',
          type: 'error',
        },
      });
    }
  };

  return (
    <>
      <title>{t('title', {title: item?.title ?? t('titleUnknown')})}</title>
      <main>
        <section className="py-5 container">
          <Loader isLoading={isLoading} />
          {!isLoading && item && (
            <>
              <div className="row">
                <div className="col-lg-3 d-none d-lg-inline-block">
                  <ImageWithFallback
                    src={item.imageUrl}
                    alt={item.title}
                    width="300"
                    height="450"
                    priority
                    className="img-fluid rounded-3 shadow-lg"
                  />
                </div>
              </div>
              <div className="col">
                <h3 className="d-inline">
                  <I18NLink
                    href={{
                      pathname: '/title/[id]',
                      params: {id: item.imdbId},
                    }}
                    className="text-decoration-none">
                    {item.titleFormatted}
                  </I18NLink>
                </h3>
                <div className="d-inline align-top mb-5">
                  <Link href={item.imdbUrl} className="pb-2 m-1" target="_blank">
                    <Image src="/imdb.svg" alt="IMDB Link" height="20" width="40" />
                  </Link>
                  <Link className="pb-2 m-1" href={item.youtubeUrl} target="_blank">
                    <Image src="/youtube.svg" alt="Youtube Link" height="20" width="35" />
                  </Link>
                </div>
              </div>
              {item.allDataGathered && <p className="pb-2 m-0">{item.genre}</p>}
              {item.director && (
                <p className="p-0 m-0">
                  <strong>{t('director')}: </strong>
                  {item.director}
                </p>
              )}
              {item.writer && (
                <p className="p-0 m-0">
                  <strong>{t('writer')}: </strong>
                  {item.writer}
                </p>
              )}
              {item.actors && (
                <p className="p-0 m-0">
                  <strong>{t('actors')}: </strong>
                  {item.actors}
                </p>
              )}
              {isEpisode() && (
                <>
                  <p className="p-0 m-0">
                    <strong>{t('episode')}: </strong>
                    {item.episodeNumberFormatted} - {item.title}
                  </p>
                  {item.show && (
                    <p className="p-0 m-0">
                      <strong>{t('show')}: </strong>
                      <I18NLink
                        href={{
                          pathname: '/title/[id]',
                          params: {id: item.show},
                        }}>
                        {item.showTitle}
                      </I18NLink>
                    </p>
                  )}
                </>
              )}
              {item.allDataGathered && (
                <>
                  {!isShow() && (
                    <p className="p-0 m-0">
                      <strong>{isReleased() ? t('released') : t('release')} </strong>
                      {item.releaseDate && format.dateTime(item.releaseDate, 'short')}
                    </p>
                  )}
                  {isShow() && (
                    <p className="p-0 m-0">
                      <strong>{t('upcomingEpisode')}: </strong>
                      {(item.upcomingEpisode && (
                        <>
                          {item.upcomingEpisode.episodeNumberFormatted} - {item.upcomingEpisode.title}
                          {(item.nextReleaseDate && <>({format.dateTime(item.nextReleaseDate, 'short')})</>) || (
                            <>{t('upcomingEpisodeUnknownReleaseDateText')}</>
                          )}
                        </>
                      )) || (
                        <>
                          {(!item.showHasEnded && t('showNotEndedText')) || (
                            <>{item.yearEnd && t('showEndedText', {year: item.yearEnd})}</>
                          )}
                        </>
                      )}
                    </p>
                  )}
                </>
              )}
              <p className="pt-1">{item.plot}</p>
              {(!isAuthLoading && isAuthenticated && (
                <>
                  {!isEpisode() && (
                    <>
                      {(!item.subscription && (
                        <button
                          data-testid="add-to-watchlist"
                          onClick={() => addToWatchList(item.imdbId)}
                          className="small btn btn-outline-warning m-1">
                          <i className="bi bi-plus-circle"></i> {t('addToWatchlist')}
                        </button>
                      )) || (
                        <button
                          onClick={() => removeFromWatchlist(item.subscription!)}
                          className="small btn btn-outline-danger m-1">
                          <i className="bi bi-x-circle"></i> {t('removeFromWatchlist')}
                        </button>
                      )}
                    </>
                  )}
                  {isAdmin && (
                    <>
                      <button
                        aria-expanded="false"
                        className="small btn btn-outline-light dropdown-toggle m-1"
                        data-bs-toggle="dropdown"
                        type="button">
                        {t('adminDropdownButtonText')}
                      </button>
                      <div className="dropdown">
                        <ul aria-labelledby="admin-dropdown" className="dropdown-menu dropdown-menu-dark">
                          <li>
                            <button
                              onClick={() => submitMetadataJob(item.imdbId)}
                              className="dropdown-item"
                              type="button">
                              {t('loadMetadataButtonText')}
                            </button>
                          </li>
                        </ul>
                      </div>
                    </>
                  )}
                </>
              )) || (
                <I18NLink className="small btn btn-outline-warning m-1" href="/login">
                  {t('login')}
                </I18NLink>
              )}
            </>
          )}
          {!isLoading && !item && <div className="alert alert-danger">{t('itemNotFound')}</div>}
        </section>
      </main>
    </>
  );
}
