import {User} from '@/models/User';
import {UserCreate} from '@/models/UserCreate';
import {apiClient} from '@/api/apiClient';

export const useUser = () => {
  const createUser = async (user: UserCreate) => {
    const response = await apiClient.post(`/users/`, user.toDto());
    return User.fromDto(response);
  };
  const getCurrentUser = async () => {
    const response = await apiClient.get(`/users/me/`);
    return User.fromDto(response.data);
  };

  const updateCurrentUser = async (user: User) => {
    const response = await apiClient.put(`/users/me/`, user.toDto());
    return User.fromDto(response.data);
  };

  const deleteCurrentUser = async () => {
    await apiClient.delete(`/users/me/`);
  };

  const syncPlexWatchlist = async () => {
    await apiClient.post(`/users/sync-plex-watchlist/`);
  };

  const activate = async (uid: string, token: string) => {
    await apiClient.post(`/users/activate/`, {uid, token});
  };

  const resendActivation = async (email: string) => {
    await apiClient.post(`/users/resend-activation/`, {email});
  };

  const updateEmail = async (currentPassword: string, newEmail: string) => {
    const data = {
      current_password: currentPassword,
      new_email: newEmail,
    };
    await apiClient.post(`/users/update-email/`, data);
  };

  const confirmEmailUpdate = async (uid: string, token: string, newEmailAddress: string) => {
    const data = {uid, token, new_email: newEmailAddress};
    await apiClient.post(`/users/confirm-email-update/`, data);
  };

  const updatePassword = async (currentPassword: string, newPassword: string) => {
    const data = {
      current_password: currentPassword,
      new_password: newPassword,
    };
    await apiClient.post(`/users/update-password/`, data);
  };

  const resetPassword = async (email: string) => {
    await apiClient.post(`/users/reset-password/`, {email});
  };

  const confirmPasswordReset = async (uid: string, token: string, newPassword: string) => {
    const data = {uid, token, new_password: newPassword};
    await apiClient.post(`/users/confirm-password-reset/`, data);
  };

  return {
    createUser,
    getCurrentUser,
    updateCurrentUser,
    deleteCurrentUser,
    syncPlexWatchlist,
    activate,
    resendActivation,
    updateEmail,
    confirmEmailUpdate,
    updatePassword,
    resetPassword,
    confirmPasswordReset,
  };
};
