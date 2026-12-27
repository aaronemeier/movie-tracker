export class User {
  constructor(
    public username: string,
    public email: string,
    public language: string,
    public sendNotifications: boolean,
    public sendDailyNotifications: boolean,
    public calendarEnabled: boolean,
    public calendarUrl: string,
    public plexWatchlistRssUrl: string,
    public isAdmin: boolean
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  static fromDto(dto: any): User {
    return new User(
      dto.username,
      dto.email,
      dto.language,
      dto.send_notifications,
      dto.send_daily_notifications,
      dto.calendar_enabled,
      dto.calendar_url,
      dto.plex_watchlist_rss_url,
      dto.is_superuser
    );
  }

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  toDto(): any {
    return {
      username: this.username,
      email: this.email,
      language: this.language,
      send_notifications: this.sendNotifications,
      send_daily_notifications: this.sendDailyNotifications,
      calendar_enabled: this.calendarEnabled,
      calendar_url: this.calendarUrl,
      plex_watchlist_rss_url: this.plexWatchlistRssUrl,
      is_superuser: this.isAdmin,
    };
  }
}
