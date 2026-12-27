import {MediaItem} from './MediaItem';

export class MediaSubscription {
  constructor(
    public uuid: string | null = null,
    public mediaInfo: MediaItem | string
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaSubscription {
    return new MediaSubscription(
      data.uuid,
      data?.media_info !== null ? MediaItem.fromDto(data.media_info) : data.media
    );
  }

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static toDto(data: MediaSubscription): any {
    return {
      media: data.mediaInfo instanceof MediaItem ? data.mediaInfo.imdbId : data.mediaInfo,
    };
  }

  public get media(): MediaItem | null {
    return this.mediaInfo instanceof MediaItem ? this.mediaInfo : null;
  }
}

export class MediaSubscriptionResponse {
  constructor(
    public count: number,
    public next: number | null,

    public page: number,
    public previous: number | null,

    public results: MediaSubscription[],
    public totalPages: number
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaSubscriptionResponse {
    return new MediaSubscriptionResponse(
      data.count,
      data.next,
      data.page,
      data.previous,
      data.results.map(MediaSubscription.fromDto),
      data.total_pages
    );
  }
}
