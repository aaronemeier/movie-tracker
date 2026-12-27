import {MediaSubscription, MediaSubscriptionResponse} from '@/models/MediaSubscription';
import {apiClient} from '@/api/apiClient';

export const useMediaSubscription = () => {
  const getSubscriptions = async (page = 1, query = ''): Promise<MediaSubscriptionResponse> => {
    const response = await apiClient.get(`/media/subscriptions/?page=${page}&search=${query}`);
    return MediaSubscriptionResponse.fromDto(response.data);
  };

  const createSubscription = async (subscription: MediaSubscription): Promise<MediaSubscription> => {
    const response = await apiClient.post(`/media/subscriptions/`, MediaSubscription.toDto(subscription));
    return MediaSubscription.fromDto(response.data);
  };

  const deleteSubscription = async (id: string) => {
    await apiClient.delete(`/media/subscriptions/${id}/`);
  };

  return {getSubscriptions, createSubscription, deleteSubscription};
};
