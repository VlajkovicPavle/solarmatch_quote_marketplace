export const createQuoteMessages = {
  title: 'Create quote',
  description: 'Enter your offer for project #{id}.',
  created: 'Quote created.',
  conflict:
    'This project changed or closed. Return to the project list and review the current details before you submit a quote.',
  fields: {
    system_size_kw: 'System size (kW)',
    total_price: 'Total price ($)',
    panel_manufacturer: 'Panel manufacturer',
    panel_count: 'Number of solar panels',
    warranty_years: 'Warranty (years)',
    estimated_annual_production_kwh: 'Estimated annual production (kWh)',
    message: 'Message (optional)',
  },
  errors: {
    system_size_kw: 'Enter a size from 0.001 to 100 kW.',
    total_price: 'Enter an amount from $0 to $1,000,000 in whole cents.',
    panel_manufacturer: 'Enter a panel manufacturer.',
    panel_count: 'Enter a whole number greater than zero.',
    warranty_years: 'Enter zero or a positive whole number.',
    estimated_annual_production_kwh:
      'Enter a production estimate greater than zero.',
  },
}
