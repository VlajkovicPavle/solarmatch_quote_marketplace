import { afterEach, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { queryClient } from '../src/api/query-client.service'
import { currentUserQueryKey } from '../src/auth/current-user-cache'
import type { UserSummaryResponseDto } from '../src/auth/dto/user-summary-response.dto'
import { Role } from '../src/auth/model/role.model'
import { router } from '../src/router/router'
import { requireSession } from '../src/router/session.guard'

function createGuardedRouter() {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: router.options.routes,
  })
  testRouter.beforeEach(requireSession)
  return testRouter
}

afterEach(() => {
  queryClient.clear()
  vi.restoreAllMocks()
})

it('redirects a signed-out visitor from projects to sign-in', async () => {
  // Arrange
  const router = createGuardedRouter()
  queryClient.setQueryData(currentUserQueryKey, null)

  // Act
  await router.push('/projects')

  // Assert
  expect(router.currentRoute.value.path).toBe('/sign-in')
})

it('opens sign-in without an account check', async () => {
  // Arrange
  const router = createGuardedRouter()
  const accountCheck = vi.spyOn(queryClient, 'query').mockResolvedValue(null)

  // Act
  await router.push('/sign-in')

  // Assert
  expect(router.currentRoute.value.path).toBe('/sign-in')
  expect(accountCheck).not.toHaveBeenCalled()
})

it.each([Role.Homeowner, Role.Installer])(
  'allows a signed-in %s to open projects',
  async (role) => {
    // Arrange
    const router = createGuardedRouter()
    const identity = {
      id: 1,
      name: 'Alex',
      surname: 'Rivera',
      email: 'alex@example.com',
    }
    const account: UserSummaryResponseDto =
      role === Role.Installer
        ? { ...identity, type: role, company_name: null }
        : { ...identity, type: role }
    queryClient.setQueryData(currentUserQueryKey, account)

    // Act
    await router.push('/projects')

    // Assert
    expect(router.currentRoute.value.path).toBe('/projects')
  },
)
