# How to build a frontend feature

Start with the [shared feature rules](../../docs/how-to-build-a-feature.md) for ownership, code, tests, and documentation.

## Connect the page to the API

1. Identify the account role, entry page, action, and expected result in the [user flows](user-flows.md).
2. If the feature needs a page, declare its route in the feature directory. Follow the [route access rules](api-and-state.md#sessions-and-route-access).
3. If the feature calls the backend, use its endpoint contract and the [API request conventions](api-and-state.md#api-requests).
4. Validate inbound JSON with Zod Mini (`zod/mini`). Derive the response type with `z.infer<typeof schema>`. Use plain TypeScript types for outbound requests and internal data.
5. Use precise TypeScript types. Do not use explicit or implicit `any`, `unknown`, or type assertions such as `value as T` or `<T>value`.

## Build the interface

1. Choose the [component layer](ui-conventions.md#atomic-design-rule) and reuse its controls. Follow the [prop name conventions](ui-conventions.md#component-props).
2. Keep form drafts and submission state in the [form composable](ui-conventions.md#form-state). Follow the [shared state and props rule](ui-conventions.md#shared-state-and-props) for values that another component owns.
3. For repeated input that triggers requests, check [when to debounce input](ui-conventions.md#when-to-debounce-input).
4. After a successful asynchronous change, follow the [toast rules](api-and-state.md#toast-notifications) for the confirmation.

## Verify the change

1. Run the relevant [frontend checks](../README.md#run-and-check).
2. Check the affected user flow with the applicable account roles. For layout changes, check [wide and narrow views](ui-conventions.md#page-header-and-spacing-rule).
3. Update the [frontend topic guide](../README.md) that describes the result.
