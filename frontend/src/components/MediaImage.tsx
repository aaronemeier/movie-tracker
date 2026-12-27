import {Constants} from '@/config';
import React from 'react';
import {useTranslations} from 'next-intl';
import {MediaItem} from '@/models/MediaItem';
import {MediaSearchItem} from '@/models/MediaSearchItem';

export function MediaImage(props: {item: MediaItem | MediaSearchItem | null}) {
  const t = useTranslations('MediaImage');
  return (
    <>
      {/* Not using next/image here because it does not support
        the onError event handler to set a fallback image. */}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={props.item?.imageUrl ?? Constants.UNKNOWN_COVER}
        onError={e => {
          const target = e.currentTarget as HTMLImageElement;
          target.src = Constants.UNKNOWN_COVER;
        }}
        width="30"
        height="30"
        alt={t('posterAlt', {title: props.item?.title ?? ''})}
        className="img-fluid rounded-0"
      />
    </>
  );
}
