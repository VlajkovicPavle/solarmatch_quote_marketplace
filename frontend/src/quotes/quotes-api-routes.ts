export const QUOTES_API_ROUTES = {
  installerQuotes: { path: 'installer/v1/quotes' },
  projectQuotes: { path: (id: number) => `homeowner/v1/projects/${id}/quotes` },
  acceptQuote: {
    path: (projectId: number, quoteId: number) =>
      `homeowner/v1/projects/${projectId}/quotes/${quoteId}/accept`,
  },
  createQuote: { path: (id: number) => `installer/v1/projects/${id}/quotes` },
  editQuote: { path: (id: number) => `installer/v1/quotes/${id}/edit` },
  withdrawQuote: { path: (id: number) => `installer/v1/quotes/${id}/withdraw` },
  quoteAddress: { path: (id: number) => `installer/v1/quotes/${id}/address` },
}
