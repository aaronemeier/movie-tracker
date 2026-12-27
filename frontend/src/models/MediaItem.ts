import {parseISO} from 'date-fns';
import {Constants} from '@/config';

export enum MediaType {
  MOVIE = 0,
  SHOW,
  EPISODE,
  UNKNOWN,
}

export enum MediaSearchType {
  ALL = 0,
  MOVIE,
  SHOW,
  IMDB,
}

export class MediaItem {
  constructor(
    public imdbId: string,
    public updatedAt: Date,
    public mediaType: MediaType,
    public title: string,
    public titleFormatted: string,
    public yearStart: number,
    public yearEnd: number | null,
    public imageUrl: string,
    public imdbUrl: string,
    public allDataGathered: boolean,
    public releaseDate: Date | null,
    public genre: string,
    public director: string,
    public writer: string,
    public actors: string,
    public plot: string,
    public dvdReleaseDate: Date | null,
    public totalSeasons: number | null,
    public show: string | null,
    public showTitle: string | null,
    public season: number | null,
    public episode: number | null,
    public episodeNumberFormatted: string | null,
    public subscription: string | null,
    public isReleased: boolean,
    public upcomingEpisode: MediaItem | null
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaItem {
    return new MediaItem(
      // Basic
      data.imdb_id,
      parseISO(data.updated_at),
      data.media_type,
      data.title,
      data.title_formatted,
      data.year_start,
      data.year_end,
      data?.image_url ? data.image_url : Constants.UNKNOWN_COVER,
      data.imdb_url,
      // Additional
      data.all_data_gathered,
      data?.release_date ? parseISO(data.release_date) : null,
      data.genre,
      data.director,
      data.writer,
      data.actors,
      data.plot,
      data?.dvd_release_date ? parseISO(data.dvd_release_date) : null,
      data.total_seasons,
      data.show,
      data.show_title,
      data.season,
      data.episode,
      data.episode_number_formatted,
      data.subscription,
      data.is_released,
      data?.upcoming_episode ? MediaItem.fromDto(data.upcoming_episode) : null
    );
  }

  public get nextReleaseDate(): Date | null {
    switch (this.mediaType) {
      case MediaType.MOVIE:
        return this.releaseDate;
      case MediaType.SHOW:
        if (this.upcomingEpisode) {
          if (this.upcomingEpisode.releaseDate) {
            return this.upcomingEpisode.releaseDate;
          }
          if (this.upcomingEpisode.episode === 1 && this.upcomingEpisode.season === 1) {
            return this.upcomingEpisode.releaseDate;
          }
        }
    }
    return null;
  }

  public get showHasEnded(): boolean {
    if (this.mediaType !== MediaType.SHOW) {
      return false;
    }
    if (this.yearEnd) {
      const currentYear = new Date().getFullYear();
      if (currentYear < this.yearEnd) {
        return false;
      }
      if (!this.nextReleaseDate) {
        return true;
      }
      return this.nextReleaseDate.getFullYear() <= this.yearEnd;
    }
    return false;
  }

  public get youtubeUrl(): string {
    const title = encodeURIComponent(`"${this.title} Trailer"`);
    return `https://www.youtube.com/results?search_query=${title}`;
  }
}

export class MediaItemResponse {
  constructor(
    public count: number,
    public next: number | null,
    public page: number,
    public previous: number | null,
    public results: MediaItem[],
    public totalPages: number
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  public static fromDto(data: any): MediaItemResponse {
    return new MediaItemResponse(
      data.count,
      data.next,
      data.page,
      data.previous,
      data.results.map(MediaItem.fromDto),
      data.total_pages
    );
  }
}
