import {MediaType} from './MediaItem';
import {Constants} from '@/config';

export class MediaSearchItem {
  constructor(
    public imdbId: string,
    public title: string,
    public yearStart: string,
    public imageUrl: string,
    public resultType: MediaType
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaSearchItem {
    return new MediaSearchItem(
      data.imdb_id,
      data.title,
      data.year_start,
      data?.image_url ? data.image_url : Constants.UNKNOWN_COVER,
      data.result_type
    );
  }
}

export class MediaSearchResponse {
  constructor(
    public count: number,
    public next: number | null,

    public page: number,
    public previous: number | null,

    public results: MediaSearchItem[],
    public totalPages: number
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaSearchResponse {
    return new MediaSearchResponse(
      data.count,
      data.next,
      data.page,
      data.previous,
      data.results.map(MediaSearchItem.fromDto),
      data.total_pages
    );
  }
}
