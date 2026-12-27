'use client';

import {MediaSearchType} from '@/models/MediaItem';
import {MediaSearchResponse} from '@/models/MediaSearchItem';
import {apiClient} from '@/api/apiClient';

export const useSearch = () => {
  const search = async (
    query: string,
    page: number = 1,
    mediaSearchType = MediaSearchType.ALL
  ): Promise<MediaSearchResponse> => {
    const payload = {
      query: query
        .replace(/[^\w\s]/g, '')
        .replace(/\s+/g, ' ')
        .trim(),
      media_type: mediaSearchType,
      page,
    };
    const response = await apiClient.post('media/search/', payload);
    return MediaSearchResponse.fromDto(response.data);
  };

  return {search};
};
