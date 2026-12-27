import {User} from './User';

export class Credential {
  constructor(
    public user: User,
    public accessToken: string,
    public refreshToken: string
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  static fromDto(dto: any): Credential {
    return new Credential(User.fromDto(dto.user), dto.access, dto.refresh);
  }
}
