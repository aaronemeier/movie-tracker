export class UserCreate {
  constructor(
    public email: string,
    public password: string,
    public language: string
  ) {}

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  toDto(): any {
    return {
      email: this.email,
      password: this.password,
      language: this.language,
    };
  }
}
