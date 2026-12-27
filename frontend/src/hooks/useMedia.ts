'use client';

import {MediaItem, MediaItemResponse} from '@/models/MediaItem';
import {apiClient} from '@/api/apiClient';

export const useMedia = () => {
  const getUpcomingMedia = async (page: number, pageSize = 5): Promise<MediaItemResponse> => {
    const response = await apiClient.get(`/media/?page=${page}&page_size=${pageSize}`);
    return MediaItemResponse.fromDto(response.data);
  };

  const getMediaItem = async (id: string): Promise<MediaItem> => {
    const response = await apiClient.get(`/media/${id}/`);
    return MediaItem.fromDto(response.data);
  };

  const submitCheckMetadataJob = async (id: string): Promise<void> => {
    await apiClient.post(`/media/submit-check-metadata-job/${id}/`);
  };

  return {getUpcomingMedia, getMediaItem, submitCheckMetadataJob};
};
