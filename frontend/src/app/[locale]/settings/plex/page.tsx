'use client';

import React, {useEffect, useState} from 'react';
import {useTranslations} from 'next-intl';
import {z} from 'zod';
import {useForm} from 'react-hook-form';
import {standardSchemaResolver} from '@hookform/resolvers/standard-schema';
import {useUser} from '@/hooks/useUser';
import {User} from '@/models/User';
import clsx from 'clsx';
import Loader from '@/components/Loader';

export default function PlexSettingsPage() {
  const t = useTranslations('PlexSettingsPage');
  const [currentUser, setCurrentUser] = useState<User>();
  const {getCurrentUser, updateCurrentUser, syncPlexWatchlist} = useUser();
  const [isLoadingCurrentUser, setIsLoadingCurrentUser] = useState(true);
  const [syncState, setSyncState] = useState<'idle' | 'syncing' | 'success' | 'error'>('idle');

  useEffect(() => {
    getCurrentUser()
      .then(user => {
        setCurrentUser(user);
        // eslint-disable-next-line react-hooks/immutability
        setValue('plexWatchlistRssUrl', user!.plexWatchlistRssUrl);
      })
      .finally(() => {
        setIsLoadingCurrentUser(false);
      });

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const plexUpdateSchema = z.object({
    plexWatchlistRssUrl: z.union([z.literal(''), z.url({message: t('invalidUrl')})]),
  });
  type PlexUpdateSchema = z.infer<typeof plexUpdateSchema>;
  const {
    register,
    handleSubmit,
    setError,
    setValue,
    formState: {errors, isSubmitted, isSubmitting, isSubmitSuccessful},
  } = useForm<PlexUpdateSchema>({
    resolver: standardSchemaResolver(plexUpdateSchema),
  });

  const onSubmit = async (data: PlexUpdateSchema) => {
    if (!currentUser) {
      return;
    }
    // eslint-disable-next-line react-hooks/immutability
    currentUser.plexWatchlistRssUrl = data.plexWatchlistRssUrl;

    try {
      const updatedUser = await updateCurrentUser(currentUser);
      setCurrentUser(updatedUser);
    } catch (error) {
      console.log(error);
      setError('plexWatchlistRssUrl', {message: t('unknownError')});
    }
  };

  const syncNow = async () => {
    setSyncState('syncing');
    try {
      await syncPlexWatchlist();
      setSyncState('success');
    } catch (error) {
      console.log(error);
      setSyncState('error');
    }
  };

  return (
    <>
      <title>{t('title')}</title>
      <Loader isLoading={isSubmitting || syncState === 'syncing'} />
      {currentUser && (
        <form onSubmit={handleSubmit(onSubmit)}>
          {isSubmitted && (
            <div>
              {(!isSubmitSuccessful && <p className="alert alert-danger m-3">{t('errorUpdatePlex')}</p>) || (
                <p className="alert alert-success m-3">{t('successUpdatePlex')}</p>
              )}
            </div>
          )}
          {syncState === 'success' && <p className="alert alert-success m-3">{t('successSync')}</p>}
          {syncState === 'error' && <p className="alert alert-danger m-3">{t('errorSync')}</p>}
          <p className="text-muted m-1">{t('description')}</p>
          <div className="row g-3">
            <div className="col">
              <div className="form-group form-floating has-validation m-1">
                <input
                  data-testid="plex-watchlist-rss-url"
                  {...register('plexWatchlistRssUrl')}
                  className={clsx([
                    'form-control form-floating border-0',
                    errors.plexWatchlistRssUrl ? ' is-invalid' : '',
                  ])}
                  type="url"
                  placeholder="https://rss.plex.tv/..."
                />
                <label className="form-label" htmlFor="plexWatchlistRssUrl">
                  {t('labelPlexWatchlistRssUrl')}
                </label>
                {errors.plexWatchlistRssUrl && (
                  <div className="invalid-feedback">{errors.plexWatchlistRssUrl.message}</div>
                )}
              </div>
            </div>
          </div>
          <hr />
          <button
            className="btn btn-dark btn-sm float-start"
            type="button"
            data-testid="plex-sync-now"
            disabled={!currentUser.plexWatchlistRssUrl || syncState === 'syncing'}
            onClick={() => {
              syncNow().catch(console.error);
            }}>
            {t('buttonSyncNow')}
          </button>
          <button className="btn btn-warning btn-sm float-end" type="submit">
            {t('buttonSaveChanges')}
          </button>
        </form>
      )}
      <Loader isLoading={isLoadingCurrentUser} />
      {!isLoadingCurrentUser && !currentUser && <p className="alert alert-danger">{t('loadingError')}</p>}
    </>
  );
}
