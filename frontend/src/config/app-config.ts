export type AppConfig = {
  readonly apiPrefix: string
}

declare const __APP_CONFIG__: AppConfig

export const appConfig = __APP_CONFIG__
